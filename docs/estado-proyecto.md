# Estado del proyecto — Plataforma de Solicitudes para Clientes (Grupo 1)

**Última actualización:** 06-12-2026  
**Rama estable:** `main`  
**Repositorio:** `https://github.com/plobosg-afk/senaletica-solicitudes`

## Decisiones aprobadas
- **Proyecto asignado:** Grupo 1 — Plataforma de Solicitudes para Clientes.
- **Perfiles y cuentas:** Acceso con cuentas ficticias para `Cliente` e `Interno`.
- **Flujo de estados:** `Recibido` → `En revisión` → `Finalizado`.
- **Pantallas definidas:** `/login`, `/cliente/solicitudes`, `/cliente/nueva-solicitud` y `/interno/solicitudes`.
- **Adjuntos:** Máximo 1 archivo por solicitud (`.pdf`, `.jpg`, `.jpeg`, `.png`, hasta `5 MB`), almacenado localmente fuera de Git con metadatos en MySQL.
- **Stack acordado:** React + Vite (`frontend/`), FastAPI (`backend/`) y MySQL en Ubuntu Server.

## Estado actual por rol
- **Patricio Lobos (Líder / Infraestructura):** Repo creado, plantillas subidas y PR de Requisitos/UX recibido. Completando `AGENTS.md` y `docs/estado-proyecto.md`; siguiente paso: preparar MySQL y Python en Ubuntu Server.
- **Luis Morgado (Requisitos y UX):** Entregó `docs/requerimientos.md` y `docs/diseno.md` en PR `#1`. Pendiente solo limpieza menor de marcadores de plantilla si aplica.
- **Juan Bugueño (Datos / Back-End):** Listo para iniciar `docs/arquitectura.md`, `docs/modelo-datos.md`, `docs/api.md` y `database/schema.sql` a partir del diseño aprobado.
- **Iván Alegría (Front-End):** Listo para iniciar `frontend/` con React + Vite según `docs/diseno.md`.
- **Rodrigo Garay (Calidad):** Redactando casos de prueba del flujo completo en `docs/pruebas.md` y apoyando revisión de PRs.

## Próximos pasos inmediatos
1. Cerrar fusión de `docs/requerimientos` (`#1`) y de `docs/reglas-agente` en `main`.
2. Juan publica el modelo relacional (`database/schema.sql`) y contrato HTTP (`docs/api.md`).
3. Iván levanta la estructura inicial de `frontend/` en paralelo con el diseño de las 4 vistas.
4. Patricio configura MySQL (puerto `3306` local), entorno Python (`.venv`) y `.env.example` en Ubuntu Server.
5. Integración Back-End + Front-End, pruebas de flujo completo y auditoría de seguridad con Rodrigo.