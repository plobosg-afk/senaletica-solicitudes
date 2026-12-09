# Arquitectura

Plataforma de Solicitudes para Clientes (Grupo 1). Prototipo de laboratorio, no un sistema de producción.

Estado del documento: **propuesta del rol 3; el backend ya está implementado y probado en un entorno de desarrollo (MariaDB)**. Todo lo marcado como *propuesta* está sin comprobar; la sección "Verificación pendiente" lista lo que el equipo debe confirmar en Ubuntu Server y registrar con evidencia.

## Componentes

| Componente | Responsabilidad | Comunicación |
| --- | --- | --- |
| **Frontend** (React + Vite) | Interfaz de cliente e interno: login, formulario, adjuntos, seguimiento, historial. Corre en el equipo de desarrollo. | HTTP/JSON hacia la API en `http://IP_UBUNTU:8000`. Guarda el token JWT en memoria o `sessionStorage`. |
| **API** (FastAPI + Uvicorn) | Autenticación, autorización por rol y área, validación de entradas y archivos, reglas de negocio, acceso a la base. Documentación automática en `/docs`. | Recibe HTTP desde el frontend (puerto 8000). Se conecta a MySQL por `127.0.0.1:3306` con SQLAlchemy 2.x. |
| **Base de datos** (MySQL 8.x) | Persistencia de usuarios, solicitudes, catálogos, metadatos de adjuntos e historial. | Solo acepta conexiones locales (`127.0.0.1`). Usuario de aplicación con SELECT, INSERT y UPDATE. |
| **Almacenamiento de adjuntos** (disco de Ubuntu) | Guarda los archivos subidos, fuera del repositorio y fuera de cualquier carpeta pública. | Solo la API lee y escribe. La descarga pasa por un endpoint autenticado. |
| **Servidor** (Ubuntu Server) | Único servidor del grupo. Aloja MySQL, la API y los adjuntos. | Red privada del laboratorio. |
| **Cliente** (navegador en equipos de desarrollo) | Ejecuta la app de Vite y consulta la API. | Puerto 5173 (Vite, local) y 8000 (API en Ubuntu). |

Responsabilidades por capa:

- El frontend solo muestra y valida para ayudar al usuario; **no es una barrera de seguridad**.
- La API es la única que decide quién puede ver o cambiar qué.
- MySQL protege la integridad (FK, CHECK, únicos), pero no conoce las reglas de acceso.

## Diagrama

```mermaid
flowchart LR
    subgraph DEV["Equipo de desarrollo (red privada)"]
        NAV["Navegador"]
        VITE["React + Vite<br/>:5173"]
        NAV --> VITE
    end

    subgraph UBU["Ubuntu Server (único servidor)"]
        API["FastAPI + Uvicorn<br/>0.0.0.0:8000"]
        FS[("Adjuntos en disco<br/>UPLOAD_DIR")]
        DB[("MySQL 8.x<br/>127.0.0.1:3306")]
        API -- "SQLAlchemy<br/>usuario limitado" --> DB
        API -- "lee / escribe" --> FS
    end

    VITE -- "HTTP JSON + JWT<br/>http://IP_UBUNTU:8000" --> API
    FW{{"Cortafuegos: 8000 solo desde equipos autorizados<br/>3306 sin acceso externo"}} -.-> API
```

Flujo principal (recorrido de demostración):

1. El cliente envía correo y clave a `POST /auth/login`; la API devuelve un JWT (60 min).
2. El frontend envía el token en `Authorization: Bearer ...` en cada petición.
3. El cliente crea la solicitud (`POST /solicitudes`); la API copia el área desde el tipo de señal, guarda el estado `recibido` y registra la primera fila de historial en una transacción.
4. El cliente sube el adjunto (`POST /solicitudes/{id}/adjuntos`, multipart); la API valida tamaño y tipo real, guarda el archivo con nombre UUID y registra los metadatos.
5. El usuario interno (de la misma área) cambia el estado; la API actualiza la solicitud y agrega historial en una transacción.
6. El cliente consulta su listado, el estado actual y el historial; solo ve lo suyo.

## Entorno y decisiones

### Distribución (propuesta)

| Elemento | Valor propuesto | Estado |
| --- | --- | --- |
| Sistema del servidor | Ubuntu Server (versión LTS del laboratorio) | Por confirmar versión |
| Python en Ubuntu | 3.11 o superior, con `venv` | Por confirmar |
| MySQL | 8.x, solo en `127.0.0.1:3306` | Por comprobar |
| API | Uvicorn en `0.0.0.0:8000` (exigido por la ficha para la red privada) | Por comprobar |
| Frontend | Vite en `:5173` en cada equipo de desarrollo | Por comprobar |
| IP privada de Ubuntu | `IP_UBUNTU` (la define el rol 6) | Pendiente |
| Zona horaria | La API trabaja y entrega todo en UTC (`Z`); no depende de la zona del servidor. El frontend muestra hora local. | Implementado y probado |

### Puertos y acceso

| Puerto | Servicio | Quién puede acceder |
| --- | --- | --- |
| 3306 | MySQL | Solo `127.0.0.1` (`bind-address = 127.0.0.1`). Ningún equipo cliente. |
| 8000 | FastAPI | Solo las IP de los equipos autorizados del grupo. |
| 5173 | Vite (desarrollo) | Solo el propio equipo de desarrollo. |
| 22 | SSH | Administración; fuera del alcance de este documento. |

Comandos propuestos para el rol 6 (no ejecutados aún):

```bash
# MySQL solo local: en /etc/mysql/mysql.conf.d/mysqld.cnf debe figurar
#   bind-address = 127.0.0.1
sudo systemctl restart mysql

# API accesible solo desde equipos autorizados (repetir por cada IP)
sudo ufw allow from IP_EQUIPO_AUTORIZADO to any port 8000 proto tcp
sudo ufw enable            # confirmar antes que SSH esté permitido

# Verificación
sudo ss -ltnp              # 3306 debe aparecer en 127.0.0.1, 8000 en 0.0.0.0
```

### Dependencias del backend (propuesta)

| Paquete | Uso |
| --- | --- |
| `fastapi`, `uvicorn` | API y servidor ASGI |
| `sqlalchemy` (2.x), `pymysql` | ORM y controlador MySQL |
| `pydantic`, `pydantic-settings` | Validación de entradas y carga de `.env` |
| `PyJWT` | Emisión y verificación de tokens |
| `bcrypt` | Hash de contraseñas |
| `python-multipart` | Recepción de archivos |
| `pytest`, `httpx` (solo desarrollo) | Pruebas de la API |

Versiones fijadas en `backend/requirements.txt` (y `requirements-dev.txt` para pruebas). La firma real de los adjuntos (PDF, PNG, JPG) se verifica en el código propio, sin biblioteca adicional.

### Estructura propuesta de `backend/`

```
backend/
├── main.py              # crea la app, CORS, routers
├── config.py            # Settings (lee .env)
├── database.py          # engine y sesión SQLAlchemy
├── models.py            # modelos ORM (espejo de database/schema.sql)
├── schemas.py           # esquemas Pydantic de entrada y salida
├── security.py          # bcrypt, JWT, dependencias de autorización
├── routers/             # auth.py, solicitudes.py, adjuntos.py, catalogos.py
├── services/            # archivos.py (validación y guardado), limitador.py (bloqueo de login), presentacion.py (salidas)
├── scripts/             # crear_usuario.py (alta de cuentas sin SQL manual)
├── tests/               # pruebas pytest de integración
├── requirements.txt
└── .env.example         # sin secretos (coordinar con el rol 6)
```

El esquema de la base **no lo crea la API**: lo define `database/schema.sql`. Los modelos ORM deben coincidir con él.

### Variables de entorno (`backend/.env`, no se versiona)

| Variable | Valor / ejemplo | Nota |
| --- | --- | --- |
| `DB_HOST` | `127.0.0.1` | Fijo. |
| `DB_PORT` | `3306` | |
| `DB_NAME` | `senaletica_solicitudes` | |
| `DB_USER` | `senaletica_app` | Usuario limitado. |
| `DB_PASSWORD` | *(secreto, solo en Ubuntu)* | Nunca en Git. |
| `SECRET_KEY` | *(secreto, aleatorio y largo)* | Firma de los JWT. |
| `JWT_ALGORITHM` | `HS256` | |
| `ACCESS_TOKEN_MINUTES` | `60` | |
| `UPLOAD_DIR` | p. ej. `/var/lib/senaletica/adjuntos` | Fuera del repo y con permisos solo para el usuario del servicio. |
| `MAX_UPLOAD_MB` | `5` | |
| `MAX_ADJUNTOS_POR_SOLICITUD` | `5` | |
| `LOGIN_MAX_INTENTOS` | `5` | Fallos seguidos antes del bloqueo. |
| `LOGIN_BLOQUEO_MINUTOS` | `15` | Duración del bloqueo (por IP + correo). |
| `CORS_ORIGINS` | `http://localhost:5173` (más los orígenes reales de Vite) | Lista separada por comas. Sin `*`. |

Frontend: `VITE_API_URL=http://IP_UBUNTU:8000`.

### CORS

La API acepta solo los orígenes de `CORS_ORIGINS`, con los métodos y cabeceras necesarios (`Authorization`, `Content-Type`). El origen es el que ve el navegador (normalmente `http://localhost:5173`, o `http://IP_EQUIPO:5173` si Vite se expone en la red). Se prohíbe `*`.

### Decisiones de arquitectura

| Decisión | Motivo | Alternativa descartada |
| --- | --- | --- |
| JWT de 60 min en cabecera `Authorization` | Simple, sin sesión en servidor, adecuado al prototipo. | Sesiones con cookie: más estado y trabajo de CSRF. |
| SQLAlchemy 2.x + Pydantic | Consultas parametrizadas (previene inyección SQL), modelos tipados. | SQL directo: más código y más riesgo. |
| Esquema en `schema.sql`, no autogenerado | Reproducible y revisable por el docente y por el rol 6. | `create_all()` al iniciar la API. |
| Adjuntos en disco, metadatos en MySQL | Evita guardar binarios en la base; sin almacenamiento cloud (límite de la ficha). | BLOB en MySQL. |
| Descarga de adjuntos solo por endpoint autenticado | Impide acceso por URL adivinable. | Carpeta pública. |
| Un solo servidor (Ubuntu) | Exigido por la ficha. | — |

### Seguridad en la arquitectura

- Contraseñas con bcrypt; mensajes de login genéricos para no revelar si el correo existe.
- Bloqueo del login tras 5 intentos fallidos (HTTP 429 con `Retry-After`); un acceso correcto reinicia el contador. Vive en memoria: se pierde al reiniciar la API.
- Cabeceras `X-Content-Type-Options: nosniff` y `X-Frame-Options: DENY` en todas las respuestas.
- Dependencias revisadas con `pip-audit`: la primera auditoría detectó 17 vulnerabilidades en PyJWT 2.7.0; se actualizó a 2.15.1 y la segunda auditoría no encontró ninguna.
- Autorización en la API por cada petición (cliente: solo lo suyo; interno: solo su área).
- Consultas siempre parametrizadas; entradas validadas con Pydantic.
- Archivos: tamaño máximo, lista blanca de tipos, tipo real verificado, nombre generado por el servidor, almacenamiento fuera del repo.
- Secretos solo en `backend/.env` en Ubuntu; `.gitignore` ya excluye `.env`, `uploads/` y `backups/`.
- No se publica el servidor en Internet; la red es privada del laboratorio.
- Límite conocido: el tráfico va por HTTP sin TLS en la red del laboratorio. Para producción se necesitaría HTTPS.

## Verificación pendiente (comprobar y registrar con evidencia)

| Verificación | Responsable sugerido | Evidencia |
| --- | --- | --- |
| `schema.sql` y `seed.sql` ejecutan en MySQL real de Ubuntu | Rol 3 / 6 | Captura 03 |
| MySQL escucha solo en 127.0.0.1 (`ss -ltnp`) | Rol 6 | Captura 03 |
| `/docs` abre desde un equipo autorizado y falla desde uno no autorizado | Rol 6 / 7 | Captura 03 |
| CORS acepta el origen real de Vite | Rol 4 / 5 | Captura 04 |
| Versiones reales de Ubuntu, Python y MySQL | Rol 6 | Actualizar este documento |
