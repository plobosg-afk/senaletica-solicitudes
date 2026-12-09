"""Validación y almacenamiento seguro de adjuntos.

Controles: lista blanca de extensiones, verificación de la firma real del archivo
(no se confía en Content-Type ni en la extensión), tamaño máximo, nombre en disco
generado por el servidor (UUID) y permisos 600.
"""
import hashlib
import os
import re
import uuid
from dataclasses import dataclass
from pathlib import Path

from fastapi import HTTPException, UploadFile, status

# extensión permitida -> (tipo MIME, extensión canónica en disco)
EXTENSIONES = {
    ".pdf": ("application/pdf", ".pdf"),
    ".png": ("image/png", ".png"),
    ".jpg": ("image/jpeg", ".jpg"),
    ".jpeg": ("image/jpeg", ".jpg"),
}
_CHUNK = 64 * 1024


def detectar_mime(cabecera: bytes) -> str | None:
    if cabecera.startswith(b"%PDF-"):
        return "application/pdf"
    if cabecera.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if cabecera.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    return None


def limpiar_nombre(nombre: str | None) -> str:
    """Conserva solo el nombre base, sin rutas ni caracteres de control."""
    base = re.split(r"[\\/]", nombre or "")[-1]
    base = re.sub(r"[\x00-\x1f\x7f]", "", base).strip()
    return (base or "archivo")[:255]


@dataclass
class ArchivoGuardado:
    nombre_original: str
    nombre_almacenado: str
    tipo_mime: str
    tamano_bytes: int
    sha256: str


def guardar_archivo(archivo: UploadFile, destino: Path, max_bytes: int) -> ArchivoGuardado:
    nombre_original = limpiar_nombre(archivo.filename)
    ext = Path(nombre_original).suffix.lower()
    if ext not in EXTENSIONES:
        raise HTTPException(status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, "Formato no permitido. Use PDF, PNG o JPG")
    mime_esperado, ext_disco = EXTENSIONES[ext]

    flujo = archivo.file
    cabecera = flujo.read(16)
    flujo.seek(0)
    if detectar_mime(cabecera) != mime_esperado:
        raise HTTPException(
            status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, "El contenido del archivo no corresponde a su extensión"
        )

    nombre_almacenado = f"{uuid.uuid4().hex}{ext_disco}"
    ruta = destino / nombre_almacenado
    tamano = 0
    sha = hashlib.sha256()
    try:
        with open(ruta, "xb") as salida:
            os.chmod(ruta, 0o600)
            while chunk := flujo.read(_CHUNK):
                tamano += len(chunk)
                if tamano > max_bytes:
                    raise HTTPException(
                        413,
                        f"El archivo supera el máximo de {max_bytes // (1024 * 1024)} MB",
                    )
                sha.update(chunk)
                salida.write(chunk)
        if tamano == 0:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "El archivo está vacío")
    except BaseException:
        ruta.unlink(missing_ok=True)
        raise
    return ArchivoGuardado(nombre_original, nombre_almacenado, mime_esperado, tamano, sha.hexdigest())


def ruta_segura(destino: Path, nombre_almacenado: str) -> Path:
    ruta = (destino / nombre_almacenado).resolve()
    if destino.resolve() not in ruta.parents:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Archivo no encontrado")
    return ruta
