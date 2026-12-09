from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from database import get_db
from models import EstadoSolicitud, TipoSenal, Usuario
from schemas import EstadoOut, RefArea, TipoSenalOut
from security import get_current_user

router = APIRouter(prefix="/catalogos", tags=["Catálogos"])


@router.get("/tipos-senal", response_model=list[TipoSenalOut], summary="Tipos de señal activos")
def tipos_senal(db: Session = Depends(get_db), _: Usuario = Depends(get_current_user)):
    filas = db.scalars(
        select(TipoSenal).options(joinedload(TipoSenal.area)).where(TipoSenal.activo.is_(True)).order_by(TipoSenal.nombre)
    ).all()
    return [
        TipoSenalOut(id=t.id, nombre=t.nombre, descripcion=t.descripcion, area=RefArea(id=t.area.id, nombre=t.area.nombre))
        for t in filas
    ]


@router.get("/estados", response_model=list[EstadoOut], summary="Estados posibles de una solicitud")
def estados(db: Session = Depends(get_db), _: Usuario = Depends(get_current_user)):
    return [
        EstadoOut(codigo=e.codigo, nombre=e.nombre, orden=e.orden)
        for e in db.scalars(select(EstadoSolicitud).order_by(EstadoSolicitud.orden)).all()
    ]
