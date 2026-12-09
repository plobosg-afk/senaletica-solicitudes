from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload, selectinload

from config import get_settings
from database import get_db
from models import Adjunto, EstadoSolicitud, HistorialEstado, Solicitud, TipoSenal, Usuario
from schemas import AdjuntoOut, CambioEstado, SolicitudCrear, SolicitudDetalle, SolicitudLista
from security import ahora_utc, get_current_user, require_cliente, require_interno
from services import archivos
from services.presentacion import solicitud_detalle, solicitud_resumen

router = APIRouter(prefix="/solicitudes", tags=["Solicitudes"])


def _alcance(usuario: Usuario):
    """Filtro de autorización: cliente = solo lo suyo; interno = solo su área."""
    if usuario.rol == "cliente":
        return Solicitud.cliente_id == usuario.id
    return Solicitud.area_id == usuario.area_id


def _opciones():
    return (
        joinedload(Solicitud.tipo_senal), joinedload(Solicitud.area), joinedload(Solicitud.estado),
        joinedload(Solicitud.cliente), selectinload(Solicitud.adjuntos),
    )


def _cargar(db: Session, usuario: Usuario, solicitud_id: int) -> Solicitud:
    """Devuelve la solicitud solo si el usuario puede verla. Si no, 404 (no revela que existe)."""
    consulta = select(Solicitud).options(*_opciones()).where(Solicitud.id == solicitud_id, _alcance(usuario))
    s = db.scalars(consulta).unique().first()
    if s is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Solicitud no encontrada")
    return s


def _detalle(db: Session, usuario: Usuario, solicitud_id: int) -> SolicitudDetalle:
    db.expire_all()
    return solicitud_detalle(_cargar(db, usuario, solicitud_id))


@router.post("", response_model=SolicitudDetalle, status_code=status.HTTP_201_CREATED,
             summary="Crear solicitud (cliente)")
def crear(datos: SolicitudCrear, usuario: Usuario = Depends(require_cliente), db: Session = Depends(get_db)):
    tipo = db.get(TipoSenal, datos.tipo_senal_id)
    if tipo is None or not tipo.activo:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "El tipo de señal no existe o no está disponible")
    recibido = db.scalar(select(EstadoSolicitud).where(EstadoSolicitud.codigo == "recibido"))
    ahora = ahora_utc()
    s = Solicitud(
        cliente_id=usuario.id, tipo_senal_id=tipo.id, area_id=tipo.area_id,  # área destino = la del tipo
        estado_id=recibido.id, titulo=datos.titulo, descripcion=datos.descripcion, cantidad=datos.cantidad,
        medidas=datos.medidas, ubicacion=datos.ubicacion, fecha_deseada=datos.fecha_deseada,
        observaciones=datos.observaciones, creado_en=ahora, actualizado_en=ahora,
    )
    db.add(s)
    db.flush()
    db.add(HistorialEstado(solicitud_id=s.id, estado_anterior_id=None, estado_nuevo_id=recibido.id,
                           usuario_id=usuario.id, comentario="Solicitud creada", cambiado_en=ahora))
    db.commit()
    return _detalle(db, usuario, s.id)


@router.get("", response_model=SolicitudLista, summary="Listar solicitudes (cliente: propias; interno: de su área)")
def listar(
    estado: str | None = Query(default=None, pattern=r"^[a-z_]{1,30}$", description="Filtrar por código de estado"),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    usuario: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    filtros = [_alcance(usuario)]
    if estado:
        filtros.append(Solicitud.estado.has(EstadoSolicitud.codigo == estado))
    total = db.scalar(select(func.count()).select_from(Solicitud).where(*filtros))
    filas = db.scalars(
        select(Solicitud).options(*_opciones()).where(*filtros)
        .order_by(Solicitud.creado_en.desc(), Solicitud.id.desc()).limit(limit).offset(offset)
    ).unique().all()
    return SolicitudLista(total=total, limit=limit, offset=offset, items=[solicitud_resumen(s) for s in filas])


@router.get("/{solicitud_id}", response_model=SolicitudDetalle, summary="Detalle, adjuntos e historial")
def detalle(solicitud_id: int, usuario: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    return solicitud_detalle(_cargar(db, usuario, solicitud_id))


@router.patch("/{solicitud_id}/estado", response_model=SolicitudDetalle, summary="Cambiar estado (usuario interno)")
def cambiar_estado(solicitud_id: int, datos: CambioEstado,
                   usuario: Usuario = Depends(require_interno), db: Session = Depends(get_db)):
    # Bloquea la fila hasta el commit para que dos cambios simultáneos no se pisen.
    db.execute(select(Solicitud.id).where(Solicitud.id == solicitud_id).with_for_update())
    s = _cargar(db, usuario, solicitud_id)
    nuevo = db.scalar(select(EstadoSolicitud).where(EstadoSolicitud.codigo == datos.estado))
    if nuevo is None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Estado desconocido")
    anterior = s.estado
    if nuevo.id == anterior.id:
        raise HTTPException(status.HTTP_409_CONFLICT, "La solicitud ya está en ese estado")
    if nuevo.orden < anterior.orden and not datos.comentario:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Retroceder o reabrir una solicitud exige un comentario")
    ahora = ahora_utc()
    s.estado_id = nuevo.id
    s.actualizado_en = ahora
    db.add(HistorialEstado(solicitud_id=s.id, estado_anterior_id=anterior.id, estado_nuevo_id=nuevo.id,
                           usuario_id=usuario.id, comentario=datos.comentario, cambiado_en=ahora))
    db.commit()
    return _detalle(db, usuario, solicitud_id)


@router.post("/{solicitud_id}/adjuntos", response_model=AdjuntoOut, status_code=status.HTTP_201_CREATED,
             summary="Adjuntar especificación (cliente dueño)")
def subir_adjunto(solicitud_id: int, archivo: UploadFile = File(...),
                  usuario: Usuario = Depends(require_cliente), db: Session = Depends(get_db)):
    cfg = get_settings()
    s = _cargar(db, usuario, solicitud_id)
    if len(s.adjuntos) >= cfg.max_adjuntos_por_solicitud:
        raise HTTPException(status.HTTP_409_CONFLICT,
                            f"Máximo {cfg.max_adjuntos_por_solicitud} archivos por solicitud")
    guardado = archivos.guardar_archivo(archivo, cfg.upload_dir, cfg.max_upload_bytes)
    try:
        adj = Adjunto(
            solicitud_id=s.id, subido_por=usuario.id, nombre_original=guardado.nombre_original,
            nombre_almacenado=guardado.nombre_almacenado, tipo_mime=guardado.tipo_mime,
            tamano_bytes=guardado.tamano_bytes, sha256=guardado.sha256, subido_en=ahora_utc(),
        )
        db.add(adj)
        db.commit()
    except Exception:
        db.rollback()
        (cfg.upload_dir / guardado.nombre_almacenado).unlink(missing_ok=True)
        raise
    return AdjuntoOut(id=adj.id, nombre_original=adj.nombre_original, tipo_mime=adj.tipo_mime,
                      tamano_bytes=adj.tamano_bytes, subido_en=adj.subido_en)


@router.get("/{solicitud_id}/adjuntos/{adjunto_id}/descargar", summary="Descargar adjunto (autorizado)",
            response_class=FileResponse)
def descargar_adjunto(solicitud_id: int, adjunto_id: int,
                      usuario: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    s = _cargar(db, usuario, solicitud_id)  # aplica la misma autorización que el detalle
    adj = next((a for a in s.adjuntos if a.id == adjunto_id), None)
    if adj is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Adjunto no encontrado")
    ruta = archivos.ruta_segura(get_settings().upload_dir, adj.nombre_almacenado)
    if not ruta.is_file():
        raise HTTPException(status.HTTP_404_NOT_FOUND, "El archivo no está disponible en el servidor")
    return FileResponse(ruta, media_type=adj.tipo_mime, filename=adj.nombre_original,
                        headers={"X-Content-Type-Options": "nosniff", "Cache-Control": "private, no-store"})
