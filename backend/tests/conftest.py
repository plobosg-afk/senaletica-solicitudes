"""Pruebas de integración: usan la base MySQL real configurada en .env (datos de laboratorio).

Requisitos: haber ejecutado database/schema.sql y database/seed.sql, definir backend/.env
y exportar la contraseña de las cuentas de demostración (no está en el repositorio):
    read -rs DEMO_PASSWORD && export DEMO_PASSWORD
Cada ejecución agrega solicitudes de prueba (la API no borra datos). Usar solo en la base del laboratorio.
"""
import os

import pytest
from fastapi.testclient import TestClient

from main import app

PASSWORD_DEMO = os.environ.get("DEMO_PASSWORD")
if not PASSWORD_DEMO:
    pytest.exit(
        "Falta DEMO_PASSWORD: exporte la contraseña de las cuentas de demostración "
        "(se la entrega el responsable de Back-End; no está en el repositorio).",
        returncode=2,
    )
CUENTAS = {
    "cliente1": "cliente1@example.com",
    "cliente2": "cliente2@example.com",
    "seguridad": "interno.seguridad@example.com",   # área 1
    "informativa": "interno.informativa@example.com",  # área 2
    "vial": "interno.vial@example.com",             # área 3
}

PDF_VALIDO = b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\ntrailer\n<< /Root 1 0 R >>\n%%EOF\n"
PNG_VALIDO = b"\x89PNG\r\n\x1a\n" + b"\x00" * 64


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c


def _login(client, email, password=PASSWORD_DEMO):
    return client.post("/auth/login", json={"email": email, "password": password})


@pytest.fixture(scope="session")
def tokens(client):
    out = {}
    for clave, email in CUENTAS.items():
        r = _login(client, email)
        assert r.status_code == 200, r.text
        out[clave] = {"Authorization": f"Bearer {r.json()['access_token']}"}
    return out


@pytest.fixture()
def solicitud_cliente1(client, tokens):
    """Solicitud nueva de cliente1, tipo 1 (Seguridad Industrial -> área 1)."""
    r = client.post("/solicitudes", headers=tokens["cliente1"], json={
        "titulo": "Prueba automática", "tipo_senal_id": 1,
        "descripcion": "Solicitud creada por la prueba automática", "cantidad": 3,
    })
    assert r.status_code == 201, r.text
    return r.json()
