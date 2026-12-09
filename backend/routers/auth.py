from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from config import get_settings
from database import get_db
from models import Usuario
from schemas import LoginEntrada, LoginSalida, UsuarioOut
from security import crear_token, get_current_user, verificar_password
from services.limitador import LimitadorLogin
from services.presentacion import usuario_out

router = APIRouter(prefix="/auth", tags=["Autenticación"])

_cfg = get_settings()
limitador = LimitadorLogin(_cfg.login_max_intentos, _cfg.login_bloqueo_minutos * 60)


@router.post("/login", response_model=LoginSalida, summary="Iniciar sesión")
def login(datos: LoginEntrada, request: Request, db: Session = Depends(get_db)):
    clave = f"{request.client.host if request.client else '?'}|{datos.email.lower()}"
    espera = limitador.segundos_restantes(clave)
    if espera:  # bloqueado: no se evalúa la contraseña
        raise HTTPException(
            status.HTTP_429_TOO_MANY_REQUESTS,
            f"Demasiados intentos fallidos. Intente nuevamente en {-(-espera // 60)} minuto(s)",
            headers={"Retry-After": str(espera)},
        )
    usuario = db.scalar(select(Usuario).where(Usuario.email == datos.email.lower()))
    hash_guardado = usuario.password_hash if usuario and usuario.activo else None
    if not verificar_password(datos.password, hash_guardado):
        limitador.registrar_fallo(clave)
        # Mensaje genérico: no revela si el correo existe.
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Correo o contraseña incorrectos")
    limitador.registrar_exito(clave)
    return LoginSalida(
        access_token=crear_token(usuario),
        expira_en_minutos=get_settings().access_token_minutes,
        usuario=usuario_out(usuario),
    )


@router.get("/me", response_model=UsuarioOut, summary="Usuario autenticado")
def me(usuario: Usuario = Depends(get_current_user)):
    return usuario_out(usuario)
