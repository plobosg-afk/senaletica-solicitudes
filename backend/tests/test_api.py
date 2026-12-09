import io

from tests.conftest import PASSWORD_DEMO, PDF_VALIDO, PNG_VALIDO, _login


# ---------------------------- Autenticación ----------------------------
def test_login_correcto(client):
    r = _login(client, "cliente1@example.com")
    assert r.status_code == 200
    j = r.json()
    assert j["token_type"] == "bearer" and j["usuario"]["rol"] == "cliente"
    assert "password" not in str(j).lower().replace("password_hash", "")


def test_login_clave_incorrecta_y_correo_inexistente_dan_el_mismo_mensaje(client):
    a = _login(client, "cliente1@example.com", "incorrecta")
    b = _login(client, "noexiste@example.com")
    assert a.status_code == b.status_code == 401
    assert a.json() == b.json()


def test_sin_token_o_token_invalido_es_401(client):
    assert client.get("/solicitudes").status_code == 401
    assert client.get("/solicitudes", headers={"Authorization": "Bearer abc.def.ghi"}).status_code == 401


def test_me(client, tokens):
    r = client.get("/auth/me", headers=tokens["vial"])
    assert r.status_code == 200 and r.json()["area_id"] == 3


# ------------------------------ Catálogos ------------------------------
def test_catalogos(client, tokens):
    tipos = client.get("/catalogos/tipos-senal", headers=tokens["cliente1"]).json()
    assert len(tipos) >= 4 and {"id", "nombre", "area"} <= set(tipos[0])
    estados = [e["codigo"] for e in client.get("/catalogos/estados", headers=tokens["cliente1"]).json()]
    assert estados[:3] == ["recibido", "en_revision", "finalizado"]
    assert client.get("/catalogos/tipos-senal").status_code == 401


# ------------------------- Solicitudes y permisos -------------------------
def test_crear_solicitud_estado_inicial_y_area_automatica(client, solicitud_cliente1):
    s = solicitud_cliente1
    assert s["estado"]["codigo"] == "recibido"
    assert s["area"]["id"] == 1  # el área sale del tipo de señal
    assert len(s["historial"]) == 1 and s["historial"][0]["estado_anterior"] is None


def test_validaciones_de_entrada(client, tokens):
    base = {"titulo": "Titulo valido", "tipo_senal_id": 1, "descripcion": "Descripción válida", "cantidad": 1}
    h = tokens["cliente1"]
    assert client.post("/solicitudes", headers=h, json={**base, "cantidad": 0}).status_code == 422
    assert client.post("/solicitudes", headers=h, json={**base, "titulo": "  "}).status_code == 422
    assert client.post("/solicitudes", headers=h, json={**base, "campo_extra": 1}).status_code == 422
    assert client.post("/solicitudes", headers=h, json={**base, "fecha_deseada": "2001-01-01"}).status_code == 422
    assert client.post("/solicitudes", headers=h, json={**base, "tipo_senal_id": 9999}).status_code == 400


def test_interno_no_puede_crear_y_cliente_no_puede_cambiar_estado(client, tokens, solicitud_cliente1):
    r = client.post("/solicitudes", headers=tokens["seguridad"], json={
        "titulo": "No debería", "tipo_senal_id": 1, "descripcion": "Intento de interno", "cantidad": 1})
    assert r.status_code == 403
    r = client.patch(f"/solicitudes/{solicitud_cliente1['id']}/estado", headers=tokens["cliente1"],
                     json={"estado": "finalizado"})
    assert r.status_code == 403


def test_cliente_solo_ve_lo_suyo(client, tokens, solicitud_cliente1):
    sid = solicitud_cliente1["id"]
    assert client.get(f"/solicitudes/{sid}", headers=tokens["cliente1"]).status_code == 200
    assert client.get(f"/solicitudes/{sid}", headers=tokens["cliente2"]).status_code == 404
    lista2 = client.get("/solicitudes", headers=tokens["cliente2"]).json()
    assert all(s["cliente"]["id"] != solicitud_cliente1["cliente"]["id"] for s in lista2["items"])


def test_interno_solo_ve_su_area(client, tokens, solicitud_cliente1):
    sid = solicitud_cliente1["id"]  # área 1
    assert client.get(f"/solicitudes/{sid}", headers=tokens["seguridad"]).status_code == 200
    assert client.get(f"/solicitudes/{sid}", headers=tokens["informativa"]).status_code == 404
    items = client.get("/solicitudes", headers=tokens["vial"]).json()["items"]
    assert items and all(s["area"]["id"] == 3 for s in items)


def test_listado_filtro_y_paginacion(client, tokens, solicitud_cliente1):
    r = client.get("/solicitudes?estado=recibido&limit=1", headers=tokens["cliente1"]).json()
    assert r["limit"] == 1 and len(r["items"]) == 1 and r["total"] >= 1
    assert r["items"][0]["estado"]["codigo"] == "recibido"
    assert client.get("/solicitudes?limit=1000", headers=tokens["cliente1"]).status_code == 422


# ---------------------------- Cambio de estado ----------------------------
def test_cambio_de_estado_historial_y_reglas(client, tokens, solicitud_cliente1):
    sid = solicitud_cliente1["id"]
    url = f"/solicitudes/{sid}/estado"
    h = tokens["seguridad"]
    r = client.patch(url, headers=h, json={"estado": "en_revision"})
    assert r.status_code == 200 and r.json()["estado"]["codigo"] == "en_revision"
    assert client.patch(url, headers=h, json={"estado": "en_revision"}).status_code == 409   # mismo estado
    assert client.patch(url, headers=h, json={"estado": "inexistente"}).status_code == 400
    assert client.patch(url, headers=tokens["informativa"], json={"estado": "finalizado"}).status_code == 404
    assert client.patch(url, headers=h, json={"estado": "finalizado"}).status_code == 200
    # retroceder exige comentario
    assert client.patch(url, headers=h, json={"estado": "en_revision"}).status_code == 400
    r = client.patch(url, headers=h, json={"estado": "en_revision", "comentario": "Reabierta por ajuste"})
    assert r.status_code == 200
    # el cliente ve el estado actualizado y el historial completo
    d = client.get(f"/solicitudes/{sid}", headers=tokens["cliente1"]).json()
    assert d["estado"]["codigo"] == "en_revision"
    assert [x["estado_nuevo"]["codigo"] for x in d["historial"]] == ["recibido", "en_revision", "finalizado", "en_revision"]


# ------------------------------- Adjuntos -------------------------------
def _subir(client, headers, sid, nombre, contenido, tipo="application/octet-stream"):
    return client.post(f"/solicitudes/{sid}/adjuntos", headers=headers, files={"archivo": (nombre, io.BytesIO(contenido), tipo)})


def test_adjunto_valido_y_descarga_autorizada(client, tokens, solicitud_cliente1):
    sid = solicitud_cliente1["id"]
    r = _subir(client, tokens["cliente1"], sid, "plano.pdf", PDF_VALIDO)
    assert r.status_code == 201, r.text
    aid = r.json()["id"]
    assert r.json()["tipo_mime"] == "application/pdf" and r.json()["tamano_bytes"] == len(PDF_VALIDO)
    url = f"/solicitudes/{sid}/adjuntos/{aid}/descargar"
    ok = client.get(url, headers=tokens["cliente1"])
    assert ok.status_code == 200 and ok.content == PDF_VALIDO
    assert ok.headers["x-content-type-options"] == "nosniff"
    assert client.get(url, headers=tokens["seguridad"]).status_code == 200      # interno del área
    assert client.get(url, headers=tokens["cliente2"]).status_code == 404       # cliente ajeno
    assert client.get(url, headers=tokens["informativa"]).status_code == 404    # otra área
    assert client.get(url).status_code == 401                                   # sin sesión
    assert client.get(f"/solicitudes/{sid}", headers=tokens["cliente1"]).json()["adjuntos_total"] == 1


def test_adjunto_rechazos(client, tokens, solicitud_cliente1):
    sid, h = solicitud_cliente1["id"], tokens["cliente1"]
    assert _subir(client, h, sid, "virus.exe", b"MZ\x90\x00").status_code == 415            # extensión
    assert _subir(client, h, sid, "falso.pdf", b"esto no es un pdf").status_code == 415      # contenido
    assert _subir(client, h, sid, "foto.png", PDF_VALIDO).status_code == 415                 # extensión≠contenido
    assert _subir(client, h, sid, "grande.pdf", PDF_VALIDO + b"0" * (5 * 1024 * 1024)).status_code == 413
    assert _subir(client, h, sid, "vacio.pdf", b"").status_code in (400, 415)
    assert _subir(client, tokens["cliente2"], sid, "ajeno.pdf", PDF_VALIDO).status_code == 404
    assert _subir(client, tokens["seguridad"], sid, "interno.pdf", PDF_VALIDO).status_code == 403


def test_nombre_malicioso_no_afecta_la_ruta(client, tokens, solicitud_cliente1):
    sid = solicitud_cliente1["id"]
    r = _subir(client, tokens["cliente1"], sid, "../../etc/passwd.png", PNG_VALIDO)
    assert r.status_code == 201
    assert r.json()["nombre_original"] == "passwd.png"


def test_limite_de_adjuntos_por_solicitud(client, tokens, solicitud_cliente1):
    sid, h = solicitud_cliente1["id"], tokens["cliente1"]
    codigos = [_subir(client, h, sid, f"a{i}.png", PNG_VALIDO).status_code for i in range(6)]
    assert codigos == [201] * 5 + [409]


def test_health(client):
    assert client.get("/health").json() == {"api": "ok", "base_de_datos": "ok"}


# ----------------------- Límite de intentos de login -----------------------
def test_login_se_bloquea_tras_intentos_fallidos_y_un_acceso_correcto_reinicia(client):
    from routers.auth import limitador
    limitador.reiniciar()
    for _ in range(5):
        assert _login(client, "bloqueo.prueba@example.com", "mala").status_code == 401
    r = _login(client, "bloqueo.prueba@example.com", "mala")
    assert r.status_code == 429 and "Retry-After" in r.headers and int(r.headers["Retry-After"]) > 0
    # otra cuenta no se ve afectada
    assert _login(client, "cliente1@example.com").status_code == 200
    # 4 fallos y luego un acceso correcto: el contador vuelve a cero
    for _ in range(4):
        assert _login(client, "cliente2@example.com", "mala").status_code == 401
    assert _login(client, "cliente2@example.com").status_code == 200
    for _ in range(4):
        assert _login(client, "cliente2@example.com", "mala").status_code == 401
    assert _login(client, "cliente2@example.com").status_code == 200
    limitador.reiniciar()


def test_cabeceras_de_seguridad(client):
    h = client.get("/health").headers
    assert h["x-content-type-options"] == "nosniff" and h["x-frame-options"] == "DENY"


# ------------------------- Inyección SQL (consultas parametrizadas) -------------------------
def test_texto_con_sql_se_trata_como_dato(client, tokens):
    payload = "x'); DROP TABLE solicitud; --"
    r = client.post("/solicitudes", headers=tokens["cliente1"], json={
        "titulo": payload, "tipo_senal_id": 1, "descripcion": "' OR '1'='1", "cantidad": 1})
    assert r.status_code == 201
    assert r.json()["titulo"] == payload and r.json()["descripcion"] == "' OR '1'='1"
    assert client.get("/solicitudes", headers=tokens["cliente1"]).status_code == 200  # la tabla sigue existiendo
    # intento de saltarse el login
    assert _login(client, "' OR '1'='1' -- ", "cualquiera").status_code == 401
    assert client.get("/solicitudes?estado=recibido'%20OR%20'1'='1", headers=tokens["cliente1"]).status_code == 422
