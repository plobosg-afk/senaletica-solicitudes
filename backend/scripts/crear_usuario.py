"""Crea un usuario (cliente o interno) sin pasar por SQL manual.

Uso (desde backend/, con el venv activo y .env configurado):
  .venv/bin/python -m scripts.crear_usuario --email nuevo@example.com \
      --nombre "Nombre Apellido" --rol cliente --empresa "Empresa Ficticia"
  .venv/bin/python -m scripts.crear_usuario --email op@example.com \
      --nombre "Operador" --rol interno --area-id 1
La contraseña se pide por teclado (no queda en el historial del shell).
"""
import argparse
import getpass
import sys

from sqlalchemy import select

from database import SessionLocal
from models import Area, Usuario
from security import ahora_utc, hash_password


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--email", required=True)
    p.add_argument("--nombre", required=True)
    p.add_argument("--rol", required=True, choices=["cliente", "interno"])
    p.add_argument("--empresa")
    p.add_argument("--area-id", type=int)
    a = p.parse_args()

    if a.rol == "interno" and a.area_id is None:
        print("Error: un usuario interno requiere --area-id"); return 1
    if a.rol == "cliente" and a.area_id is not None:
        print("Error: un cliente no tiene área"); return 1

    password = getpass.getpass("Contraseña (mínimo 10 caracteres): ")
    if len(password) < 10 or len(password.encode()) > 72:
        print("Error: la contraseña debe tener entre 10 y 72 bytes"); return 1
    if getpass.getpass("Repita la contraseña: ") != password:
        print("Error: las contraseñas no coinciden"); return 1

    with SessionLocal() as db:
        if a.area_id is not None and db.get(Area, a.area_id) is None:
            print("Error: el área no existe"); return 1
        if db.scalar(select(Usuario).where(Usuario.email == a.email.lower())):
            print("Error: ya existe un usuario con ese correo"); return 1
        db.add(Usuario(nombre_completo=a.nombre, email=a.email.lower(), password_hash=hash_password(password),
                       rol=a.rol, empresa=a.empresa, area_id=a.area_id, activo=True, creado_en=ahora_utc()))
        db.commit()
    print("Usuario creado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
