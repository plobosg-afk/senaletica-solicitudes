# Guía de integración Frontend ↔ API

Respuestas a las preguntas del Front-End. Los JSON de este documento son **respuestas reales** de la API (datos ficticios). La referencia completa está en `docs/api.md`, y Swagger interactivo en `http://IP_UBUNTU:8000/docs`.

## 1. Conexión

| Pregunta | Respuesta |
| --- | --- |
| URL y puerto | `http://IP_UBUNTU:8000`. La API corre en el Ubuntu Server, no en tu equipo. La IP la entrega el rol 6. Guárdala en `.env` de Vite: `VITE_API_URL=http://IP_UBUNTU:8000`. |
| CORS para `http://localhost:5173` | Ya está permitido por defecto. Si Vite arranca en otro puerto (5174, 5175…) o usas la IP del equipo, avisa para agregar ese origen en `CORS_ORIGINS` del servidor. |
| Antes de conectar | Abre `http://IP_UBUNTU:8000/health`. Debe responder `{"api":"ok","base_de_datos":"ok"}`. |

## 2. Login y roles

**Ruta:** `POST /auth/login` con JSON. El campo se llama **`email`** (no "usuario") y **`password`**.

```json
{ "email": "cliente1@example.com", "password": "<CONTRASEÑA_DE_DEMO>" }
```

Respuesta 200 (trae token, rol, id y nombre):

```json
{
  "access_token": "eyJhbGciOi...",
  "token_type": "bearer",
  "expira_en_minutos": 60,
  "usuario": {
    "id": 1,
    "nombre_completo": "Cliente Demo Uno",
    "email": "cliente1@example.com",
    "rol": "cliente",
    "empresa": "Empresa Ficticia Uno S.A.",
    "area_id": null,
    "area_nombre": null
  }
}
```

- `rol` vale exactamente `"cliente"` o `"interno"`. Úsalo para elegir qué pantallas mostrar.
- No existe edición ni cancelación de solicitudes por parte del cliente (la gestiona la empresa): no pongas esos botones. El adjunto es opcional.
- `GET /auth/me` devuelve ese mismo objeto `usuario` (útil al recargar la página con el token guardado).
- **Token en cada petición:** `Authorization: Bearer <access_token>`. Dura 60 minutos.
- **Credenciales incorrectas:** 401 `{"detail":"Correo o contraseña incorrectos"}`. Es el mismo mensaje exista o no el correo.
- **Token ausente, inválido o vencido:** 401 `{"detail":"No autenticado o sesión expirada"}`. Al recibirlo: borra el token y vuelve al login.
- **Demasiados intentos fallidos:** tras 5 contraseñas incorrectas seguidas para el mismo correo, el login responde 429 `{"detail":"Demasiados intentos fallidos. Intente nuevamente en N minuto(s)"}` con la cabecera `Retry-After` (segundos). Muestra ese mensaje; el bloqueo dura 15 minutos.
- **Sin permiso por rol:** 403, p. ej. `{"detail":"Acción permitida solo a usuarios internos"}`.

**Usuarios de prueba.** Todos comparten una contraseña de demostración que **no está en el repositorio**: pídesela al responsable de Back-End por un canal privado. No la escribas en el código ni en commits (en el formulario de login se escribe a mano). Solo sirve en el laboratorio:

| Correo | Rol |
| --- | --- |
| `cliente1@example.com` | cliente (tiene solicitudes de ejemplo) |
| `cliente2@example.com` | cliente |
| `interno.seguridad@example.com` | interno, área Seguridad y Evacuación |
| `interno.informativa@example.com` | interno, área Informativa y Corporativa |
| `interno.vial@example.com` | interno, área Vial |

## 3. Endpoints

La **misma ruta** `GET /solicitudes` sirve a ambos perfiles; lo que devuelve depende del token.

| Necesidad | Método y ruta | Quién |
| --- | --- | --- |
| Tipos de señal (catálogo) | `GET /catalogos/tipos-senal` | Cualquiera autenticado |
| Estados posibles | `GET /catalogos/estados` | Cualquiera autenticado |
| Crear solicitud | `POST /solicitudes` | Cliente |
| Listar mis solicitudes | `GET /solicitudes` | Cliente: solo las suyas |
| Listar solicitudes del interno | `GET /solicitudes` | Interno: **solo las de su área** (no todas) |
| Detalle con historial | `GET /solicitudes/{id}` | Cliente dueño / interno del área |
| Cambiar estado | `PATCH /solicitudes/{id}/estado` | Interno del área |
| Subir adjunto | `POST /solicitudes/{id}/adjuntos` | Cliente dueño |
| Descargar adjunto | `GET /solicitudes/{id}/adjuntos/{adjunto_id}/descargar` | Cliente dueño / interno del área |

Parámetros opcionales del listado: `?estado=recibido` (código del estado), `?limit=50` (máx. 100) y `?offset=0`. Ordenado del más reciente al más antiguo.

## 4. JSON por endpoint

### Catálogo de tipos: `GET /catalogos/tipos-senal`

```json
[
  { "id": 1, "nombre": "Seguridad Industrial", "descripcion": "Seguridad, evacuación y prohibición",
    "area": { "id": 1, "nombre": "Seguridad y Evacuación" } },
  { "id": 3, "nombre": "Informativa / Orientación", "descripcion": "Indicaciones, directorios y nombres de áreas",
    "area": { "id": 2, "nombre": "Informativa y Corporativa" } }
]
```

Hay 4 tipos. Para el desplegable usa `id` como valor y `nombre` como texto.

### Estados: valores exactos

`GET /catalogos/estados`:

```json
[ { "codigo": "recibido",    "nombre": "Recibido",    "orden": 1 },
  { "codigo": "en_revision", "nombre": "En revisión", "orden": 2 },
  { "codigo": "finalizado",  "nombre": "Finalizado",  "orden": 3 },
  { "codigo": "rechazado",   "nombre": "Rechazado",   "orden": 4 } ]
```

- **Para la lógica y para enviar** usa `codigo` (`recibido`, `en_revision`, `finalizado`, `rechazado`), en minúsculas y con guion bajo.
- **Para mostrar** usa `nombre`. Tus tres textos coinciden; falta agregar **Rechazado** (4.º estado).

### Crear solicitud: `POST /solicitudes`

**El cliente NO envía su id**: la API lo saca del token. Tampoco envía área ni estado (los asigna el servidor).

```json
{ "titulo": "Señales de evacuación", "tipo_senal_id": 1, "descripcion": "Vías de la bodega norte",
  "cantidad": 12, "medidas": "30x15 cm", "ubicacion": "Bodega norte", "fecha_deseada": "2027-01-15",
  "observaciones": "Instalación en muro" }
```

| Campo | Obligatorio | Regla |
| --- | --- | --- |
| `titulo` | Sí | 3 a 150 caracteres |
| `tipo_senal_id` | Sí | Un `id` del catálogo |
| `descripcion` | Sí | 5 a 5000 caracteres |
| `cantidad` | Sí | Entero de 1 a 10 000 |
| `medidas` | No | Hasta 150 caracteres |
| `ubicacion` | No | Hasta 255 caracteres |
| `fecha_deseada` | No | `YYYY-MM-DD`, no puede ser pasada |
| `observaciones` | No | Hasta 2000 caracteres |

No envíes campos que no estén en la tabla: se rechazan con 422. Los opcionales sin valor se pueden omitir o enviar como `null`.

Respuesta 201 (es el **detalle**; `id` es el de la solicitud nueva):

```json
{
  "id": 4, "titulo": "Señales de evacuación",
  "tipo_senal": { "id": 1, "nombre": "Seguridad Industrial" },
  "area": { "id": 1, "nombre": "Seguridad y Evacuación" },
  "estado": { "codigo": "recibido", "nombre": "Recibido" },
  "cantidad": 12, "fecha_deseada": "2027-01-15",
  "creado_en": "2026-12-06T18:34:28Z", "actualizado_en": "2026-12-06T18:34:28Z",
  "adjuntos_total": 0,
  "cliente": { "id": 1, "nombre_completo": "Cliente Demo Uno", "empresa": "Empresa Ficticia Uno S.A." },
  "descripcion": "Vías de la bodega norte", "medidas": "30x15 cm", "ubicacion": null, "observaciones": null,
  "adjuntos": [],
  "historial": [
    { "id": 9, "estado_anterior": null, "estado_nuevo": { "codigo": "recibido", "nombre": "Recibido" },
      "usuario": { "id": 1, "nombre_completo": "Cliente Demo Uno", "rol": "cliente" },
      "comentario": "Solicitud creada", "cambiado_en": "2026-12-06T18:34:28Z" }
  ]
}
```

### Listar: `GET /solicitudes`

```json
{ "total": 3, "limit": 50, "offset": 0,
  "items": [ { "id": 4, "titulo": "Señales de evacuación",
               "tipo_senal": { "id": 1, "nombre": "Seguridad Industrial" },
               "area": { "id": 1, "nombre": "Seguridad y Evacuación" },
               "estado": { "codigo": "recibido", "nombre": "Recibido" },
               "cantidad": 12, "fecha_deseada": "2027-01-15",
               "creado_en": "2026-12-06T18:34:28Z", "actualizado_en": "2026-12-06T18:34:28Z",
               "adjuntos_total": 1,
               "cliente": { "id": 1, "nombre_completo": "Cliente Demo Uno", "empresa": "Empresa Ficticia Uno S.A." } } ] }
```

Los elementos del listado **no** traen `descripcion`, `adjuntos` ni `historial`: eso viene en el detalle. Para la bandeja del interno, `cliente` y `area` ya vienen incluidos.

### Detalle: `GET /solicitudes/{id}`

Mismo objeto que la respuesta de crear. **El historial viene dentro del detalle** (no hay otro endpoint), ordenado del más antiguo al más reciente. Cada entrada de `historial` trae `estado_anterior` (`null` en la creación), `estado_nuevo`, `usuario` (quién), `comentario` y `cambiado_en` (cuándo).

### Cambiar estado: `PATCH /solicitudes/{id}/estado`

```json
{ "estado": "en_revision", "comentario": "Se revisan medidas" }
```

- `estado`: código del estado nuevo. `comentario`: opcional (hasta 500 caracteres).
- **Si el estado nuevo es anterior al actual** (p. ej. de `finalizado` a `en_revision`), el `comentario` es **obligatorio**: sin él responde 400 `{"detail":"Retroceder o reabrir una solicitud exige un comentario"}`.
- Si ya está en ese estado: 409 `{"detail":"La solicitud ya está en ese estado"}`.
- Respuesta 200: el detalle completo actualizado (con la nueva fila en `historial`).

### Formato de fechas

- Fecha con hora (`creado_en`, `actualizado_en`, `subido_en`, `cambiado_en`): **ISO 8601 en UTC con `Z`**, p. ej. `2026-12-06T18:34:28Z`. En JavaScript `new Date(valor)` la convierte a hora local; formatea con `toLocaleString("es-CL")`.
- Fecha sin hora (`fecha_deseada`): `YYYY-MM-DD`. No uses `new Date("2027-01-15")` para mostrarla (corre un día por la zona horaria); sepárala por `-` o usa `new Date("2027-01-15T00:00:00")`.

## 5. Adjunto

- **Va en una petición aparte**, después de crear la solicitud: `POST /solicitudes/{id}/adjuntos`, `multipart/form-data`, campo **`archivo`**. Flujo: crear solicitud → obtener `id` → subir archivo.
- Tipos permitidos: **PDF, PNG y JPG/JPEG**. Tamaño máximo: **5 MB** (no 2 MB). Máximo **5 archivos por solicitud**. Puedes validar 2 MB en el navegador si lo prefieres, pero el servidor acepta hasta 5 MB. El servidor revisa además el contenido real, no solo la extensión.
- No fijes `Content-Type` al enviar `FormData`: el navegador agrega el `boundary` solo.
- Respuesta 201:

```json
{ "id": 1, "nombre_original": "p.pdf", "tipo_mime": "application/pdf", "tamano_bytes": 17, "subido_en": "2026-12-06T18:34:28.869156Z" }
```

- **Descargar o mostrar:** la ruta exige el token, por lo que un `<a href>` o un `<img src>` directo no funciona (da 401). Haz `fetch` con la cabecera `Authorization`, convierte a `blob()` y usa `URL.createObjectURL`. La respuesta trae `Content-Disposition: attachment; filename="..."`. Para una vista previa, usa ese `blob URL` en un `<img>` o un `<iframe>`.

## 6. Errores

| Situación | Código | Cuerpo |
| --- | --- | --- |
| Validación de formulario | 422 | Formato estándar de FastAPI (abajo) |
| Login incorrecto | 401 | `{"detail":"Correo o contraseña incorrectos"}` |
| Token faltante o vencido | 401 | `{"detail":"No autenticado o sesión expirada"}` |
| Rol sin permiso | 403 | `{"detail":"Acción permitida solo a usuarios internos"}` (o "solo a clientes") |
| Solicitud ajena, inexistente o de otra área | **404** | `{"detail":"Solicitud no encontrada"}` |
| Regla de negocio (tipo inexistente, retroceso sin comentario) | 400 | `{"detail":"..."}` |
| Mismo estado, o más de 5 adjuntos | 409 | `{"detail":"..."}` |
| Login bloqueado por demasiados intentos | 429 | `{"detail":"Demasiados intentos fallidos. Intente nuevamente en N minuto(s)"}` |
| Archivo mayor a 5 MB | 413 | `{"detail":"El archivo supera el máximo de 5 MB"}` |
| Formato de archivo no permitido o contenido falso | 415 | `{"detail":"Formato no permitido. Use PDF, PNG o JPG"}` |

**Un cliente que pide una solicitud ajena recibe 404** (no 403), a propósito: no se revela que existe. Lo mismo para un interno con una solicitud de otra área.

El 422 por defecto de FastAPI:

```json
{ "detail": [
  { "type": "string_too_short", "loc": ["body", "titulo"], "msg": "String should have at least 3 characters", "input": "ab", "ctx": { "min_length": 3 } },
  { "type": "greater_than_equal", "loc": ["body", "cantidad"], "msg": "Input should be greater than or equal to 1", "input": 0, "ctx": { "ge": 1 } }
] }
```

`detail` es una **lista** en el 422 y un **texto** en los demás errores. El último elemento de `loc` es el nombre del campo. Los mensajes (`msg`) vienen en inglés: valida en el formulario con tus propios textos en español y usa `loc` solo para marcar el campo.

## Código de partida (`src/api.js`)

Es un punto de partida; no se ejecutó con tu proyecto, ajústalo a tu estructura.

```js
const API = import.meta.env.VITE_API_URL;
let token = sessionStorage.getItem("token");

export function setToken(t) {
  token = t;
  if (t) sessionStorage.setItem("token", t); else sessionStorage.removeItem("token");
}

export class ApiError extends Error {
  constructor(status, message, campos = {}) { super(message); this.status = status; this.campos = campos; }
}

function aError(status, data) {
  if (Array.isArray(data?.detail)) {
    const campos = {};
    for (const e of data.detail) campos[e.loc[e.loc.length - 1]] = e.msg;
    return new ApiError(status, "Revise los campos del formulario", campos);
  }
  return new ApiError(status, data?.detail ?? "Error inesperado");
}

async function request(path, { method = "GET", json, form, raw = false } = {}) {
  const headers = {};
  if (token) headers.Authorization = `Bearer ${token}`;
  let body;
  if (json !== undefined) { headers["Content-Type"] = "application/json"; body = JSON.stringify(json); }
  else if (form) body = form; // FormData: no fijar Content-Type
  const res = await fetch(`${API}${path}`, { method, headers, body });
  if (res.status === 401 && path !== "/auth/login") {
    setToken(null);
    window.location.assign("/login");
    throw new ApiError(401, "Sesión expirada");
  }
  if (!res.ok) throw aError(res.status, await res.json().catch(() => null));
  return raw ? res : res.json();
}

export const login = (email, password) => request("/auth/login", { method: "POST", json: { email, password } });
export const tiposSenal = () => request("/catalogos/tipos-senal");
export const crearSolicitud = (datos) => request("/solicitudes", { method: "POST", json: datos });
export const listarSolicitudes = (q = "") => request(`/solicitudes${q}`);          // p. ej. "?estado=recibido"
export const detalleSolicitud = (id) => request(`/solicitudes/${id}`);
export const cambiarEstado = (id, estado, comentario) =>
  request(`/solicitudes/${id}/estado`, { method: "PATCH", json: { estado, comentario } });

export function subirAdjunto(id, archivo) {
  const form = new FormData();
  form.append("archivo", archivo);
  return request(`/solicitudes/${id}/adjuntos`, { method: "POST", form });
}

export async function descargarAdjunto(solicitudId, adjuntoId, nombre) {
  const res = await request(`/solicitudes/${solicitudId}/adjuntos/${adjuntoId}/descargar`, { raw: true });
  const url = URL.createObjectURL(await res.blob());
  const a = Object.assign(document.createElement("a"), { href: url, download: nombre });
  a.click();
  URL.revokeObjectURL(url);
}
```

## Mientras la API no esté en el servidor

Puedes construir las pantallas con datos simulados copiando los JSON de este documento (los nombres de campos son definitivos). Cuando el rol 6 entregue la IP, cambia `VITE_API_URL` y quita los datos simulados. Si algo no calza, avisa con la ruta, lo que enviaste y lo que recibiste.
