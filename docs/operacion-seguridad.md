# Operación, Continuidad y Seguridad — Grupo 1 (Solicitudes)

## Entorno de servidor (Ubuntu Server)
- **Sistema operativo:** Ubuntu Server 26.04.1 LTS (VM de laboratorio en red privada).
- **Base de datos:** MySQL 8.4 escuchando exclusivamente en `127.0.0.1:3306` (no expuesto a clientes externos).
- **Base y usuario de aplicación:** Base `senaletica_db` (UTF-8 `utf8mb4`) y usuario dedicado `app_senaletica`@`127.0.0.1` con permisos mínimos (`SELECT`, `INSERT`, `UPDATE`, `DELETE`), sin usar `root` desde la aplicación.
- **Back-End:** Python 3 + entorno virtual `backend/.venv` ejecutando FastAPI con Uvicorn en el puerto `8000` dentro de la red privada del grupo.
- **Front-End:** React + Vite (`frontend/`) ejecutado en los equipos de desarrollo apuntando a `http://IP_UBUNTU:8000` mediante `VITE_API_URL`.

## Arranque y diagnóstico de servicios
Desde la terminal de Ubuntu Server:

```bash
# 1. Verificar estado de MySQL y puerto local
sudo systemctl status mysql --no-pager
sudo ss -ltnp | grep 3306

# 2. Cargar esquema inicial (primera vez o reinicio limpio)
sudo mysql senaletica_db < ~/senaletica-solicitudes/database/schema.sql

# 3. Iniciar Back-End FastAPI desde backend/
cd ~/senaletica-solicitudes/backend
.venv/bin/python -m uvicorn main:app --host 0.0.0.0 --port 8000

# 4. Comprobar salud y contrato OpenAPI desde Ubuntu
curl [http://127.0.0.1:8000/openapi.json](http://127.0.0.1:8000/openapi.json)