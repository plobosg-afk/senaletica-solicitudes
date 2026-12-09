# Contrato de la API

Plataforma de Solicitudes para Clientes (Grupo 1). Versión 0.1.0.

Estado: **implementada en `backend/` y probada** (20 pruebas automáticas contra MariaDB 10.11 y prueba HTTP real con uvicorn; `pip-audit` sin vulnerabilidades conocidas). Pendiente repetir en MySQL sobre Ubuntu Server y desde un equipo cliente. Si el código cambia, este documento se actualiza.

## URL base y autenticación

| Dato | Valor |
| --- | --- |
| URL base | `http://IP_UBUNTU:8000` (frontend: variable `VITE_API_URL`) |
| Documentación interactiva | `http://IP_UBUNTU:8000/docs` (Swagger) |
| Formato | JSON (UTF-8), salvo la subida de archivos (`multipart/form-data`) y la descarga (binario) |
| Autenticación | Token JWT en la cabecera `Authorization: Bearer <access_token>`. Se obtiene con `POST /auth/login` y dura **60 minutos**. |
| Perfiles | `cliente` e `interno`. Su permiso depende del rol y, para el interno, de su área. |
| Fechas con hora | UTC con sufijo `Z`, p. ej. `2026-12-04T01:53:40.089243Z`. El frontend las convierte a hora local. |
| Fechas sin hora | `YYYY-MM-DD` (p. ej. `fecha_deseada`). |
| CORS | Solo los orígenes de `CORS_ORIGINS` (por defecto `http://localhost:5173`). |

Reglas de acceso (las aplica la API en cada petición):

- **Cliente:** solo ve, lista y descarga adjuntos de **sus propias** solicitudes.
- **Interno:** solo ve y modifica solicitudes **de su área**. El área de una solicitud sale del tipo de señal elegido.
- Una solicitud ajena o de otra área responde **404** (no revela que existe).

## Endpoints

| Método | Ruta | Entrada | Respuesta / estado | Permisos | Requisito |
| --- | --- | --- | --- | --- | --- |
| POST | `/auth/login` | JSON `{email, password}` | 200 `LoginSalida`; 401; 429 | Público | RF-01 |
| GET | `/auth/me` | — | 200 `Usuario`; 401 | Autenticado | RF-01 |
| GET | `/catalogos/tipos-senal` | — | 200 lista de `TipoSenal` | Autenticado | RF-02 |
| GET | `/catalogos/estados` | — | 200 lista de `Estado` | Autenticado | RF-05 |
| POST | `/solicitudes` | JSON `SolicitudCrear` | 201 `SolicitudDetalle`; 400; 422 | Cliente | RF-03 |
| GET | `/solicitudes` | Query: `estado`, `limit`, `offset` | 200 `{total, limit, offset, items[]}` | Cliente (propias) / Interno (su área) | RF-06 |
| GET | `/solicitudes/{id}` | — | 200 `SolicitudDetalle`; 404 | Cliente dueño / Interno del área | RF-06 |
| PATCH | `/solicitudes/{id}/estado` | JSON `{estado, comentario?}` | 200 `SolicitudDetalle`; 400; 404; 409 | Interno del área | RF-05 |
| POST | `/solicitudes/{id}/adjuntos` | `multipart`, campo `archivo` | 201 `Adjunto`; 404; 409; 413; 415 | Cliente dueño | RF-04 |
| GET | `/solicitudes/{id}/adjuntos/{adjunto_id}/descargar` | — | 200 archivo; 404 | Cliente dueño / Interno del área | RF-04 |
| GET | `/health` | — | 200 `{api, base_de_datos}`; 503 | Público | Diagnóstico |

## Objetos

**Usuario** (`/auth/me` y dentro del login)

```json
{ "id": 1, "nombre_completo": "Cliente Demo Uno", "email": "cliente1@example.com",
  "rol": "cliente", "empresa": "Empresa Ficticia Uno S.A.", "area_id": null, "area_nombre": null }
```

**TipoSenal**: `{ "id": 1, "nombre": "Seguridad Industrial", "descripcion": "...", "area": { "id": 1, "nombre": "Seguridad y Evacuación" } }`

**Estado**: `{ "codigo": "en_revision", "nombre": "En revisión", "orden": 2 }`. Códigos: `recibido`, `en_revision`, `finalizado`, `rechazado`.

**SolicitudCrear** (entrada)

| Campo | Tipo | Obligatorio | Regla |
| --- | --- | --- | --- |
| `titulo` | texto | Sí | 3 a 150 caracteres |
| `tipo_senal_id` | entero | Sí | Debe existir y estar activo |
| `descripcion` | texto | Sí | 5 a 5000 caracteres |
| `cantidad` | entero | Sí | 1 a 10 000 |
| `medidas` | texto | No | Hasta 150 caracteres |
| `ubicacion` | texto | No | Hasta 255 caracteres |
| `fecha_deseada` | fecha `YYYY-MM-DD` | No | No puede estar en el pasado |
| `observaciones` | texto | No | Hasta 2000 caracteres |

Cualquier otro campo se rechaza (422). El área y el estado inicial (`recibido`) los asigna el servidor.

**SolicitudResumen** (elementos del listado)

```json
{ "id": 13, "titulo": "Señales de evacuación", "tipo_senal": {"id": 1, "nombre": "Seguridad Industrial"},
  "area": {"id": 1, "nombre": "Seguridad y Evacuación"}, "estado": {"codigo": "recibido", "nombre": "Recibido"},
  "cantidad": 3, "fecha_deseada": null, "creado_en": "2026-12-04T01:53:40Z",
  "actualizado_en": "2026-12-04T01:53:40Z", "adjuntos_total": 1,
  "cliente": {"id": 1, "nombre_completo": "Cliente Demo Uno", "empresa": "Empresa Ficticia Uno S.A."} }
```

**SolicitudDetalle** = Resumen + `descripcion`, `medidas`, `ubicacion`, `observaciones`, `adjuntos[]` y `historial[]`:

```json
{ "adjuntos": [ { "id": 8, "nombre_original": "plano.pdf", "tipo_mime": "application/pdf",
                  "tamano_bytes": 20480, "subido_en": "2026-12-04T01:55:00Z" } ],
  "historial": [
    { "id": 21, "estado_anterior": null, "estado_nuevo": {"codigo": "recibido", "nombre": "Recibido"},
      "usuario": {"id": 1, "nombre_completo": "Cliente Demo Uno", "rol": "cliente"},
      "comentario": "Solicitud creada", "cambiado_en": "2026-12-04T01:53:40Z" } ] }
```

El historial viene ordenado del más antiguo al más reciente.

## Reglas de negocio

| Regla | Detalle |
| --- | --- |
| Área de destino | La asigna el servidor desde el tipo de señal; el cliente no la elige ni se cambia después. |
| Cambio de estado | Cualquier estado puede pasar a otro distinto del actual. Cada cambio queda en el historial con usuario, fecha y hora. |
| Retroceder / reabrir | Pasar a un estado de menor `orden` (p. ej. `finalizado` → `en_revision`, o salir de `rechazado`) **exige `comentario`**. |
| Motivo de rechazo | El `comentario` es opcional al rechazar. |
| Adjuntos | PDF, PNG o JPG; máximo **5 MB** y **5 archivos** por solicitud. Se valida el contenido real, no solo la extensión. |
| Nombre de archivo | El servidor guarda el archivo con un nombre propio; `nombre_original` se devuelve ya sin rutas. |
| Adjunto obligatorio | **No** (confirmado): se puede crear una solicitud sin adjunto. El frontend puede sugerirlo, pero no es requisito. |
| Comentario del interno | Es visible para el cliente (viaja en el `historial`). |
| Edición o cancelación por el cliente | **No existe**: la gestiona el personal. Para anular una solicitud, el usuario interno la pasa a `rechazado` (con comentario). |
| Quién sube | Solo el cliente dueño sube adjuntos; el interno solo los descarga. |

## Errores

Todos los errores de negocio devuelven `{ "detail": "mensaje en español" }`. Los errores de validación (422) devuelven la lista estándar de FastAPI: `{ "detail": [ { "loc": ["body","cantidad"], "msg": "...", "type": "..." } ] }`.

| Código | Cuándo |
| --- | --- |
| 400 | Regla de negocio incumplida: tipo de señal inexistente, estado desconocido, retroceso sin comentario, archivo vacío. |
| 401 | Sin token, token inválido o vencido, o credenciales incorrectas en el login. |
| 403 | El rol no permite la acción (p. ej. un cliente que cambia un estado). |
| 404 | La solicitud o el adjunto no existe **o no pertenece al usuario/área**. |
| 409 | La solicitud ya está en ese estado, o se alcanzó el máximo de adjuntos. |
| 413 | El archivo supera 5 MB. |
| 429 | Login bloqueado por 5 intentos fallidos seguidos (IP + correo). Trae la cabecera `Retry-After` (segundos) y `detail` con los minutos de espera. |
| 415 | Extensión no permitida, o contenido que no corresponde a la extensión. |
| 422 | Datos de entrada inválidos (campo faltante, fuera de rango, campo desconocido, fecha pasada). |
| 503 | `/health`: la API no se conecta a la base. |

## Ejemplos (datos ficticios)

Iniciar sesión:

```bash
curl -X POST http://IP_UBUNTU:8000/auth/login -H "Content-Type: application/json" \
  -d '{"email":"cliente1@example.com","password":"CLAVE_DE_DEMO"}'
# 200 -> {"access_token":"<TOKEN>","token_type":"bearer","expira_en_minutos":60,"usuario":{...}}
# 401 -> {"detail":"Correo o contraseña incorrectos"}
```

Crear solicitud:

```bash
curl -X POST http://IP_UBUNTU:8000/solicitudes -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"titulo":"Señales de evacuación","tipo_senal_id":1,"descripcion":"Vías de la bodega norte","cantidad":12}'
# 201 -> SolicitudDetalle con estado "recibido" y un registro de historial
# 422 con "cantidad": 0 ; 400 con "tipo_senal_id": 9999
```

Subir y descargar un adjunto:

```bash
curl -X POST http://IP_UBUNTU:8000/solicitudes/13/adjuntos -H "Authorization: Bearer <TOKEN>" \
  -F "archivo=@plano_demo.pdf"
# 201 -> {"id":8,"nombre_original":"plano_demo.pdf","tipo_mime":"application/pdf","tamano_bytes":20480,...}
# 415 si es .exe o el contenido no es un PDF/PNG/JPG real ; 413 si pasa de 5 MB

curl -OJ http://IP_UBUNTU:8000/solicitudes/13/adjuntos/8/descargar -H "Authorization: Bearer <TOKEN>"
```

Cambiar estado (usuario interno):

```bash
curl -X PATCH http://IP_UBUNTU:8000/solicitudes/13/estado -H "Authorization: Bearer <TOKEN_INTERNO>" \
  -H "Content-Type: application/json" -d '{"estado":"en_revision","comentario":"Se revisan medidas"}'
# 200 -> SolicitudDetalle actualizado
# 400 al retroceder sin comentario ; 409 si ya está en ese estado ; 404 si es de otra área ; 403 si es cliente
```

## Notas para el frontend (Vite)

1. Leer la URL desde `import.meta.env.VITE_API_URL` y guardar el token en memoria (o `sessionStorage`); enviarlo en cada petición.
2. **Subida de archivos:** usar `FormData` con el campo `archivo` y **no** fijar `Content-Type` (el navegador agrega el `boundary`).
3. **Descarga:** un enlace `<a href>` no envía el token. Hacer `fetch` con la cabecera `Authorization`, convertir a `blob()` y crear un enlace temporal con `URL.createObjectURL`.
4. Al recibir **401**, borrar el token y volver al login. Mostrar `detail` en los errores 400/409/413/415 y mapear `loc` en los 422 a cada campo del formulario.
5. Orden sugerido de pantallas: login → `GET /catalogos/tipos-senal` para el desplegable → `POST /solicitudes` → `POST .../adjuntos` → listado (`GET /solicitudes`) → detalle e historial.
6. Mostrar el texto con React (que escapa el HTML); no usar `dangerouslySetInnerHTML` con datos de la API.
7. El interno puede filtrar su bandeja con `?estado=recibido`.

## Ejecutar y probar el backend

Desde la raíz del repositorio, en Ubuntu Server (la base ya creada según `docs/modelo-datos.md` y `backend/.env` ya configurado por el rol 6):

```bash
cd backend
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn main:app --host 0.0.0.0 --port 8000
# Diagnóstico:
curl http://127.0.0.1:8000/health
```

Pruebas automáticas (usan la base del laboratorio y agregan solicitudes de prueba). Necesitan la contraseña de las cuentas de demostración, que no está en el repositorio; se escribe sin que quede en pantalla ni en el historial:

```bash
read -rs DEMO_PASSWORD && export DEMO_PASSWORD
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q
```

Revisar las dependencias (resultado esperado: `No known vulnerabilities found`):

```bash
.venv/bin/python -m pip install pip-audit
.venv/bin/pip-audit -r requirements.txt
```

Crear un usuario nuevo sin tocar SQL (pide la clave por teclado):

```bash
.venv/bin/python -m scripts.crear_usuario --email nuevo@example.com --nombre "Nombre Apellido" --rol cliente --empresa "Empresa Ficticia"
.venv/bin/python -m scripts.crear_usuario --email operador@example.com --nombre "Operador" --rol interno --area-id 1
```

## Límites y pendientes conocidos

- El bloqueo de login (5 fallos, 15 minutos, por IP + correo) vive en la memoria de la API: se reinicia al reiniciar el servicio y no se comparte entre varios procesos. No hay límite general de peticiones por segundo.
- El tráfico va por HTTP sin TLS dentro de la red del laboratorio.
- La API no permite editar ni borrar solicitudes, ni desactivar usuarios (solo cambiar estado y adjuntar).
- El tamaño de la subida se limita por `Content-Length` y se vuelve a comprobar al guardar; una petición con codificación por partes puede consumir espacio temporal antes del rechazo.
- Los adjuntos subidos no se analizan con antivirus (fuera del alcance del prototipo).
- Sin paginación infinita: `limit` máximo 100 por llamada.
