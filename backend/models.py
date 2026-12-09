"""Modelos ORM. Espejo de database/schema.sql (el esquema NO se crea desde aquí)."""
from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class Area(Base):
    __tablename__ = "area"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100))
    descripcion: Mapped[str | None] = mapped_column(String(255))
    activa: Mapped[bool] = mapped_column(Boolean, default=True)


class Usuario(Base):
    __tablename__ = "usuario"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre_completo: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(150))
    password_hash: Mapped[str] = mapped_column(String(255))
    rol: Mapped[str] = mapped_column(Enum("cliente", "interno", name="rol_usuario"))
    empresa: Mapped[str | None] = mapped_column(String(120))
    area_id: Mapped[int | None] = mapped_column(ForeignKey("area.id"))
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime)

    area: Mapped[Area | None] = relationship()


class TipoSenal(Base):
    __tablename__ = "tipo_senal"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100))
    descripcion: Mapped[str | None] = mapped_column(String(255))
    area_id: Mapped[int] = mapped_column(ForeignKey("area.id"))
    activo: Mapped[bool] = mapped_column(Boolean, default=True)

    area: Mapped[Area] = relationship()


class EstadoSolicitud(Base):
    __tablename__ = "estado_solicitud"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    codigo: Mapped[str] = mapped_column(String(30))
    nombre: Mapped[str] = mapped_column(String(60))
    orden: Mapped[int] = mapped_column(Integer)


class Solicitud(Base):
    __tablename__ = "solicitud"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    cliente_id: Mapped[int] = mapped_column(ForeignKey("usuario.id"))
    tipo_senal_id: Mapped[int] = mapped_column(ForeignKey("tipo_senal.id"))
    area_id: Mapped[int] = mapped_column(ForeignKey("area.id"))
    estado_id: Mapped[int] = mapped_column(ForeignKey("estado_solicitud.id"))
    titulo: Mapped[str] = mapped_column(String(150))
    descripcion: Mapped[str] = mapped_column(Text)
    cantidad: Mapped[int] = mapped_column(Integer)
    medidas: Mapped[str | None] = mapped_column(String(150))
    ubicacion: Mapped[str | None] = mapped_column(String(255))
    fecha_deseada: Mapped[date | None] = mapped_column(Date)
    observaciones: Mapped[str | None] = mapped_column(Text)
    creado_en: Mapped[datetime] = mapped_column(DateTime)
    actualizado_en: Mapped[datetime] = mapped_column(DateTime)

    cliente: Mapped[Usuario] = relationship()
    tipo_senal: Mapped[TipoSenal] = relationship()
    area: Mapped[Area] = relationship()
    estado: Mapped[EstadoSolicitud] = relationship()
    adjuntos: Mapped[list["Adjunto"]] = relationship(order_by="Adjunto.id")
    historial: Mapped[list["HistorialEstado"]] = relationship(
        order_by="HistorialEstado.cambiado_en, HistorialEstado.id"
    )


class Adjunto(Base):
    __tablename__ = "adjunto"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    solicitud_id: Mapped[int] = mapped_column(ForeignKey("solicitud.id"))
    subido_por: Mapped[int] = mapped_column(ForeignKey("usuario.id"))
    nombre_original: Mapped[str] = mapped_column(String(255))
    nombre_almacenado: Mapped[str] = mapped_column(String(80))
    tipo_mime: Mapped[str] = mapped_column(String(50))
    tamano_bytes: Mapped[int] = mapped_column(Integer)
    sha256: Mapped[str | None] = mapped_column(String(64))
    subido_en: Mapped[datetime] = mapped_column(DateTime)


class HistorialEstado(Base):
    __tablename__ = "historial_estado"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    solicitud_id: Mapped[int] = mapped_column(ForeignKey("solicitud.id"))
    estado_anterior_id: Mapped[int | None] = mapped_column(ForeignKey("estado_solicitud.id"))
    estado_nuevo_id: Mapped[int] = mapped_column(ForeignKey("estado_solicitud.id"))
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuario.id"))
    comentario: Mapped[str | None] = mapped_column(String(500))
    cambiado_en: Mapped[datetime] = mapped_column(DateTime)

    estado_anterior: Mapped[EstadoSolicitud | None] = relationship(foreign_keys=[estado_anterior_id])
    estado_nuevo: Mapped[EstadoSolicitud] = relationship(foreign_keys=[estado_nuevo_id])
    usuario: Mapped[Usuario] = relationship()
