"""Esquemas Pydantic de entrada (validación) y salida (contrato de la API)."""
from datetime import date, datetime, timedelta, timezone
from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field, PlainSerializer, field_validator


def _utc_iso(d: datetime) -> str:
    return d.replace(tzinfo=timezone.utc).isoformat().replace("+00:00", "Z")


# Todas las fechas con hora salen en UTC con sufijo "Z" (el frontend las convierte a hora local).
FechaHoraUTC = Annotated[datetime, PlainSerializer(_utc_iso, return_type=str)]


class EntradaBase(BaseModel):
    """Rechaza campos desconocidos y recorta espacios; '' en opcionales pasa a None."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


# ----------------------------- Entradas -----------------------------
class LoginEntrada(EntradaBase):
    email: str = Field(min_length=3, max_length=150)
    password: str = Field(min_length=1, max_length=128)


class SolicitudCrear(EntradaBase):
    titulo: str = Field(min_length=3, max_length=150)
    tipo_senal_id: int = Field(ge=1)
    descripcion: str = Field(min_length=5, max_length=5000)
    cantidad: int = Field(ge=1, le=10000)
    medidas: str | None = Field(default=None, max_length=150)
    ubicacion: str | None = Field(default=None, max_length=255)
    fecha_deseada: date | None = None
    observaciones: str | None = Field(default=None, max_length=2000)

    @field_validator("medidas", "ubicacion", "observaciones", mode="after")
    @classmethod
    def _vacio_a_none(cls, v: str | None) -> str | None:
        return v or None

    @field_validator("fecha_deseada")
    @classmethod
    def _no_en_el_pasado(cls, v: date | None) -> date | None:
        # Tolerancia de 1 día por diferencia de zona horaria (el servidor trabaja en UTC).
        if v is not None and v < datetime.now(timezone.utc).date() - timedelta(days=1):
            raise ValueError("La fecha deseada no puede estar en el pasado")
        return v


class CambioEstado(EntradaBase):
    estado: str = Field(pattern=r"^[a-z_]{1,30}$", description="Código: recibido, en_revision, finalizado, rechazado")
    comentario: str | None = Field(default=None, max_length=500)

    @field_validator("comentario", mode="after")
    @classmethod
    def _vacio_a_none(cls, v: str | None) -> str | None:
        return v or None


# ------------------------------ Salidas ------------------------------
class UsuarioOut(BaseModel):
    id: int
    nombre_completo: str
    email: str
    rol: str
    empresa: str | None
    area_id: int | None
    area_nombre: str | None


class LoginSalida(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expira_en_minutos: int
    usuario: UsuarioOut


class RefArea(BaseModel):
    id: int
    nombre: str


class RefTipo(BaseModel):
    id: int
    nombre: str


class RefEstado(BaseModel):
    codigo: str
    nombre: str


class RefPersona(BaseModel):
    id: int
    nombre_completo: str


class RefCliente(RefPersona):
    empresa: str | None


class RefUsuarioHistorial(RefPersona):
    rol: str


class TipoSenalOut(BaseModel):
    id: int
    nombre: str
    descripcion: str | None
    area: RefArea


class EstadoOut(BaseModel):
    codigo: str
    nombre: str
    orden: int


class AdjuntoOut(BaseModel):
    id: int
    nombre_original: str
    tipo_mime: str
    tamano_bytes: int
    subido_en: FechaHoraUTC


class HistorialOut(BaseModel):
    id: int
    estado_anterior: RefEstado | None
    estado_nuevo: RefEstado
    usuario: RefUsuarioHistorial
    comentario: str | None
    cambiado_en: FechaHoraUTC


class SolicitudResumen(BaseModel):
    id: int
    titulo: str
    tipo_senal: RefTipo
    area: RefArea
    estado: RefEstado
    cantidad: int
    fecha_deseada: date | None
    creado_en: FechaHoraUTC
    actualizado_en: FechaHoraUTC
    adjuntos_total: int
    cliente: RefCliente


class SolicitudDetalle(SolicitudResumen):
    descripcion: str
    medidas: str | None
    ubicacion: str | None
    observaciones: str | None
    adjuntos: list[AdjuntoOut]
    historial: list[HistorialOut]


class SolicitudLista(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[SolicitudResumen]
