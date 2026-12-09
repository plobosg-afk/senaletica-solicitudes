"""Hash de contraseñas (bcrypt), tokens JWT y dependencias de autorización."""
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from config import get_settings
from database import get_db
from models import Usuario

_bearer = HTTPBearer(auto_error=False, description="Pegue el token devuelto por POST /auth/login")

# Hash falso para igualar el tiempo de respuesta cuando el correo no existe.
_HASH_FALSO = bcrypt.hashpw(b"no-existe", bcrypt.gensalt(rounds=12)).decode()


def ahora_utc() -> datetime:
    """Hora UTC sin zona (como se guarda en MySQL DATETIME)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(rounds=12)).decode()


def verificar_password(password: str, password_hash: str | None) -> bool:
    """Compara en tiempo similar exista o no el usuario. Nunca lanza excepción."""
    datos = password.encode("utf-8")
    if len(datos) > 72:  # límite de bcrypt
        return False
    try:
        return bcrypt.checkpw(datos, (password_hash or _HASH_FALSO).encode()) and password_hash is not None
    except ValueError:
        return False


def crear_token(usuario: Usuario) -> str:
    s = get_settings()
    ahora = datetime.now(timezone.utc)
    payload = {
        "sub": str(usuario.id),
        "rol": usuario.rol,
        "iat": ahora,
        "exp": ahora + timedelta(minutes=s.access_token_minutes),
    }
    return jwt.encode(payload, s.secret_key, algorithm=s.jwt_algorithm)


def _no_autenticado() -> HTTPException:
    return HTTPException(
        status.HTTP_401_UNAUTHORIZED,
        "No autenticado o sesión expirada",
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user(
    cred: HTTPAuthorizationCredentials | None = Depends(_bearer),
    db: Session = Depends(get_db),
) -> Usuario:
    if cred is None:
        raise _no_autenticado()
    s = get_settings()
    try:
        payload = jwt.decode(
            cred.credentials, s.secret_key, algorithms=[s.jwt_algorithm], options={"require": ["exp", "sub"]}
        )
        user_id = int(payload["sub"])
    except (jwt.PyJWTError, ValueError):
        raise _no_autenticado()
    usuario = db.get(Usuario, user_id)
    if usuario is None or not usuario.activo:
        raise _no_autenticado()
    return usuario


def require_cliente(usuario: Usuario = Depends(get_current_user)) -> Usuario:
    if usuario.rol != "cliente":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Acción permitida solo a clientes")
    return usuario


def require_interno(usuario: Usuario = Depends(get_current_user)) -> Usuario:
    if usuario.rol != "interno":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Acción permitida solo a usuarios internos")
    return usuario
