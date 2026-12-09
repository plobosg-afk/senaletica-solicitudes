"""Convierte objetos ORM en esquemas de salida."""
from models import Solicitud, Usuario
from schemas import (
    AdjuntoOut, HistorialOut, RefArea, RefCliente, RefEstado, RefTipo,
    RefUsuarioHistorial, SolicitudDetalle, SolicitudResumen, UsuarioOut,
)


def usuario_out(u: Usuario) -> UsuarioOut:
    return UsuarioOut(
        id=u.id, nombre_completo=u.nombre_completo, email=u.email, rol=u.rol,
        empresa=u.empresa, area_id=u.area_id, area_nombre=u.area.nombre if u.area else None,
    )


def _resumen_campos(s: Solicitud) -> dict:
    return dict(
        id=s.id, titulo=s.titulo,
        tipo_senal=RefTipo(id=s.tipo_senal.id, nombre=s.tipo_senal.nombre),
        area=RefArea(id=s.area.id, nombre=s.area.nombre),
        estado=RefEstado(codigo=s.estado.codigo, nombre=s.estado.nombre),
        cantidad=s.cantidad, fecha_deseada=s.fecha_deseada,
        creado_en=s.creado_en, actualizado_en=s.actualizado_en,
        adjuntos_total=len(s.adjuntos),
        cliente=RefCliente(id=s.cliente.id, nombre_completo=s.cliente.nombre_completo, empresa=s.cliente.empresa),
    )


def solicitud_resumen(s: Solicitud) -> SolicitudResumen:
    return SolicitudResumen(**_resumen_campos(s))


def solicitud_detalle(s: Solicitud) -> SolicitudDetalle:
    return SolicitudDetalle(
        **_resumen_campos(s),
        descripcion=s.descripcion, medidas=s.medidas, ubicacion=s.ubicacion, observaciones=s.observaciones,
        adjuntos=[
            AdjuntoOut(id=a.id, nombre_original=a.nombre_original, tipo_mime=a.tipo_mime,
                       tamano_bytes=a.tamano_bytes, subido_en=a.subido_en)
            for a in s.adjuntos
        ],
        historial=[
            HistorialOut(
                id=h.id,
                estado_anterior=RefEstado(codigo=h.estado_anterior.codigo, nombre=h.estado_anterior.nombre)
                if h.estado_anterior else None,
                estado_nuevo=RefEstado(codigo=h.estado_nuevo.codigo, nombre=h.estado_nuevo.nombre),
                usuario=RefUsuarioHistorial(id=h.usuario.id, nombre_completo=h.usuario.nombre_completo, rol=h.usuario.rol),
                comentario=h.comentario, cambiado_en=h.cambiado_en,
            )
            for h in s.historial
        ],
    )
