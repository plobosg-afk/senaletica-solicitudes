"""Punto de entrada: uvicorn main:app --host 0.0.0.0 --port 8000"""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from config import get_settings
from database import engine
from routers import auth, catalogos, solicitudes

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    yield


app = FastAPI(
    title="API Plataforma de Solicitudes de Señalética",
    version="0.1.0",
    description="Prototipo de laboratorio (Grupo 1). Para probar en /docs: haga POST /auth/login, "
                "copie access_token y péguelo en el botón Authorize.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
    expose_headers=["Content-Disposition"],
)


@app.middleware("http")
async def limitar_tamano_subida(request: Request, call_next):
    """Rechaza subidas de adjuntos evidentemente excesivas según Content-Length."""
    if request.method == "POST" and request.url.path.endswith("/adjuntos"):
        declarado = request.headers.get("content-length")
        if declarado and declarado.isdigit() and int(declarado) > settings.max_upload_bytes + 64 * 1024:
            return JSONResponse({"detail": f"El archivo supera el máximo de {settings.max_upload_mb} MB"}, status_code=413)
    return await call_next(request)


@app.middleware("http")
async def cabeceras_seguridad(request: Request, call_next):
    respuesta = await call_next(request)
    respuesta.headers.setdefault("X-Content-Type-Options", "nosniff")
    respuesta.headers.setdefault("X-Frame-Options", "DENY")
    return respuesta


app.include_router(auth.router)
app.include_router(catalogos.router)
app.include_router(solicitudes.router)


@app.get("/health", tags=["Diagnóstico"], summary="Estado del servicio y de la base de datos")
def health():
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"api": "ok", "base_de_datos": "ok"}
    except Exception:
        return JSONResponse({"api": "ok", "base_de_datos": "sin conexión"}, status_code=503)
