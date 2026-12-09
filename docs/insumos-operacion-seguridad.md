# Insumos para `docs/operacion-seguridad.md` (rol 6)

Material preparado por Arquitectura/datos y Back-End para que el rol 6 lo integre en `docs/operacion-seguridad.md`. **Una vez integrado, este archivo se elimina.** Todo lo que dice "Probado" se verificó en un entorno de desarrollo con MariaDB 10.11, no en el Ubuntu Server del grupo: el rol 6 debe repetirlo allí y registrar la evidencia (capturas 03 y 05).

## Controles y riesgos (backend y datos)

| Control | Implementación | Prueba / evidencia |
| --- | --- | --- |
| Autenticación | Login con correo y contraseña; contraseñas con bcrypt; token JWT de 60 min; mensaje de error idéntico exista o no el correo. | Probado: `test_login_*`, `test_sin_token_o_token_invalido_es_401`. |
| Bloqueo de intentos | 5 fallos seguidos (IP + correo) bloquean 15 min (HTTP 429 con `Retry-After`); un acceso correcto reinicia el contador. | Probado: `test_login_se_bloquea_...`. Limitación: vive en memoria y se pierde al reiniciar la API. |
| Permisos por usuario | Cliente: solo lo suyo. Interno: solo su área. Rol incorrecto: 403. Recurso ajeno: 404. | Probado: `test_cliente_solo_ve_lo_suyo`, `test_interno_solo_ve_su_area`, `test_interno_no_puede_crear_...`. |
| Validación de entradas | Esquemas Pydantic con límites; se rechazan campos desconocidos; fechas pasadas y cantidades fuera de rango. | Probado: `test_validaciones_de_entrada`. |
| Inyección SQL | SQLAlchemy con consultas parametrizadas; no hay SQL armado con texto del usuario. | Probado: `test_texto_con_sql_se_trata_como_dato` (el texto se guarda literal y la tabla sigue existiendo). |
| Adjuntos | Lista blanca PDF/PNG/JPG; se verifica el contenido real; máximo 5 MB y 5 archivos; nombre en disco generado por el servidor; permisos 600; descarga solo autenticada y autorizada. | Probado: `test_adjunto_valido_...`, `test_adjunto_rechazos` (exe, contenido falso, extensión distinta del contenido, 6 MB, vacío, usuario ajeno), `test_nombre_malicioso_...`. |
| Permisos de la base | Usuario `senaletica_app` con SELECT, INSERT y UPDATE solo sobre la base del proyecto; sin DELETE ni DDL; solo desde `localhost`. | Probado en MariaDB: DELETE y DROP rechazados. Repetir con `SHOW GRANTS` en MySQL. |
| Secretos | `.env` fuera de Git (`.gitignore`); `.env.example` sin valores; `SECRET_KEY` obligatoria de 32+ caracteres; clave de MySQL solo en el servidor; la contraseña de las cuentas de demostración no está en el repositorio (solo su hash) y se entrega por canal privado. | Revisión de los archivos del backend sin secretos. Verificar `git diff --cached` antes de cada commit. |
| CORS | Solo los orígenes de `CORS_ORIGINS`, sin `*`. | Probado: origen permitido recibe `Access-Control-Allow-Origin`; origen ajeno no. |
| Cabeceras | `X-Content-Type-Options: nosniff` y `X-Frame-Options: DENY`. | Probado: `test_cabeceras_de_seguridad`. |
| Dependencias (Python) | `pip-audit -r requirements.txt`. | Ver "Auditoría" más abajo. |
| Dependencias (frontend) | `npm audit` | **Pendiente** (rol 5 / 7). |
| Cifrado en tránsito | No implementado: HTTP dentro de la red privada del laboratorio. | Limitación declarada. |

## Auditoría y mejora verificada (resultado real)

1. **Revisión:** `pip-audit -r requirements.txt` sobre las dependencias fijadas.
2. **Resultado:** 17 vulnerabilidades conocidas, todas en **PyJWT 2.7.0** (correcciones hasta la versión 2.15.0).
3. **Corrección:** `requirements.txt` ahora fija PyJWT 2.15.1.
4. **Verificación posterior:** `pip-audit` devuelve `No known vulnerabilities found` y las 20 pruebas automáticas siguen pasando con la versión nueva.
5. **Mejora preventiva adicional:** bloqueo de intentos de login (probado).

Repetir `pip-audit` en Ubuntu Server (puede dar resultados distintos si el índice de vulnerabilidades cambió) y guardar la captura para la evidencia 05.

## Respaldo y recuperación

| Aspecto | Propuesta |
| --- | --- |
| Frecuencia | Una vez al día y antes de cada demostración o cambio de esquema. |
| Responsable | Beta tester del equipo, con apoyo del rol 6 para los permisos `sudo`. |
| Procedimiento | `BACKUP_DIR=$HOME/respaldos_senaletica UPLOAD_DIR=/var/lib/senaletica/adjuntos bash database/respaldo.sh` |
| Lugar seguro | Carpeta fuera del repositorio, permisos 600 (el script usa `umask 077`). Copia adicional fuera del servidor si el laboratorio lo permite. **Nunca en Git.** |
| Retención | 14 días (variable `RETENER_DIAS`). |
| Restauración de prueba | `bash database/restaurar_prueba.sh RUTA/respaldo.sql.gz` carga el respaldo en `senaletica_restauracion` y compara filas de las 7 tablas con la original. No toca la base real. |
| Restauración real | Detener la API, `sudo mysql -e "DROP DATABASE senaletica_solicitudes"`, ejecutar `database/schema.sql` y cargar el respaldo con `gunzip -c respaldo.sql.gz \| sudo mysql senaletica_solicitudes`; restaurar los adjuntos con `tar -xzf adjuntos_*.tar.gz -C /var/lib/senaletica/adjuntos`; levantar la API. |
| Programación (opcional) | `crontab -e` → `0 2 * * * BACKUP_DIR=... UPLOAD_DIR=... bash /RUTA/REPO/database/respaldo.sh >> $HOME/respaldo.log 2>&1` (requiere `sudo` sin contraseña para `mysqldump` o ejecutarlo desde el cron de root). |

## Mantención y monitoreo (comandos)

```bash
systemctl status mysql --no-pager                 # MySQL activo
sudo ss -ltnp                                     # 3306 solo en 127.0.0.1; 8000 en 0.0.0.0
curl http://127.0.0.1:8000/health                 # {"api":"ok","base_de_datos":"ok"}
curl http://127.0.0.1:8000/openapi.json | head -c 200
sudo ufw status numbered                          # 8000 solo desde equipos autorizados
```

## Ejemplo de servicio para que la API sobreviva a un reinicio (NO PROBADO)

Archivo `/etc/systemd/system/senaletica-api.service`, ajustando usuario y rutas. La API lee `backend/.env` desde su carpeta.

```ini
[Unit]
Description=API Plataforma de Solicitudes (FastAPI)
After=network.target mysql.service
Requires=mysql.service

[Service]
User=senaletica
WorkingDirectory=/opt/senaletica/backend
ExecStart=/opt/senaletica/backend/.venv/bin/python -m uvicorn main:app --host 0.0.0.0 --port 8000
Restart=on-failure
NoNewPrivileges=true

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload && sudo systemctl enable --now senaletica-api
sudo systemctl status senaletica-api --no-pager
sudo journalctl -u senaletica-api -n 50 --no-pager    # logs
```

La carpeta de adjuntos debe pertenecer al usuario del servicio con permisos 700, p. ej. `sudo install -d -o senaletica -m 700 /var/lib/senaletica/adjuntos`.

## Prueba de persistencia

Crear una solicitud y un adjunto, ejecutar `sudo systemctl restart senaletica-api` (y opcionalmente `sudo systemctl restart mysql`), y comprobar que la solicitud, su historial y la descarga del adjunto siguen disponibles.
