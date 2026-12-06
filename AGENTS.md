# Reglas del proyecto — Plataforma de Solicitudes para Clientes (Grupo 1)

## Propósito y alcance
Prototipo web para que clientes de una empresa de señalética ingresen solicitudes con especificaciones técnicas y adjuntos ficticios, y consulten su estado e historial en línea mientras el personal interno gestiona el avance.

### Incluido en el prototipo (MVP)
- Autenticación básica por perfil (`Cliente` e `Interno`) con cuentas ficticias.
- Catálogo simple de tipos de señalética y áreas de destino referenciales.
- Creación de solicitudes persistidas en MySQL con estado inicial `Recibido`.
- Carga y descarga autorizada de 1 archivo adjunto ficticio (`.pdf`, `.jpg`, `.jpeg`, `.png`, máximo `5 MB`), guardado fuera de Git y con metadatos en MySQL.
- Cambio de estado por el usuario interno (`Recibido`, `En revisión`, `Finalizado`) e historial propio del cliente.

### Fuera de alcance
- Envío de correos reales o notificaciones automáticas.
- Integración con ERP, cotizaciones, facturación o pasarelas de pago.
- Almacenamiento de archivos en la nube (S3, Firebase, etc.).
- Uso de datos personales, clientes o documentos reales de la empresa.

## Stack tecnológico obligatorio
- **Front-End:** React + Vite (`frontend/`), consumiendo la API mediante `VITE_API_URL`.
- **Back-End:** Python 3.11+ con FastAPI y Uvicorn (`backend/`), documentación automática en `/docs` y CORS habilitado para Vite.
- **Base de datos:** MySQL en Ubuntu Server (`127.0.0.1:3306`, sin exponer el puerto fuera del servidor), esquema reproducible en `database/schema.sql`.
- **Operación de laboratorio:** Ubuntu Server ejecuta MySQL (puerto `3306` local) y FastAPI (puerto `8000` en red privada). React se ejecuta en los equipos de desarrollo apuntando a `http://IP_UBUNTU:8000`.

## Reglas de colaboración y propiedad de archivos
Cada integrante trabaja únicamente en su rama y en los archivos de su rol; cualquier cambio compartido se acuerda primero en el equipo:
- **Patricio Lobos (Líder e Infraestructura):** `AGENTS.md`, `docs/estado-proyecto.md`, `docs/operacion-seguridad.md`, `.env.example` y revisión/fusión de Pull Requests hacia `main`.
- **Luis Morgado (Requisitos y UX):** `docs/requerimientos.md` y `docs/diseno.md`.
- **Juan Bugueño (Datos y Back-End):** `docs/arquitectura.md`, `docs/modelo-datos.md`, `docs/api.md`, `database/` y `backend/`.
- **Iván Alegría (Front-End):** `frontend/`.
- **Rodrigo Garay (Integración y Calidad):** `README.md`, `docs/pruebas.md` (o `tests/`) y revisión de PRs.

## Instrucciones obligatorias para asistentes de IA
1. Leer `AGENTS.md`, `docs/estado-proyecto.md` y los documentos `docs/` pertinentes antes de proponer un plan o editar archivos.
2. Modificar únicamente los archivos autorizados para el rol y la rama activa; no alterar archivos de otros roles ni hacer `push` directo a `main`.
3. Usar siempre consultas parametrizadas en MySQL, validación de entradas en servidor y cliente, y control de autorización por perfil (`Cliente` solo ve sus solicitudes).
4. Nunca incluir contraseñas reales, tokens, `.env`, `.venv/`, `node_modules/`, `dist/` ni archivos adjuntos reales en el repositorio.

## Criterio de verificación antes de abrir PR
- Documentación coherente entre `docs/requerimientos.md`, `docs/diseno.md`, `docs/modelo-datos.md` y `docs/api.md`.
- Back-End probado en Swagger (`/docs`) y conectado a MySQL real.
- Front-End compilando sin errores (`npm run build`) y consumiendo la API real.
- Pruebas de flujo completo y seguridad documentadas antes de integrar a `main`.