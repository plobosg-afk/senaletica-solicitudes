#!/usr/bin/env bash
# Respaldo de la base del proyecto (y, opcionalmente, de los adjuntos).
# Ejecutar en Ubuntu Server con un usuario con sudo. No usa contraseñas: mysqldump
# entra como root por socket local. Los respaldos contienen datos (ficticios en el
# laboratorio) y NUNCA se suben a Git (la carpeta backups/ ya está en .gitignore).
#
# Uso:   ./database/respaldo.sh
# Variables opcionales: DB_NAME, BACKUP_DIR, RETENER_DIAS, UPLOAD_DIR
set -euo pipefail

DB="${DB_NAME:-senaletica_solicitudes}"
DESTINO="${BACKUP_DIR:-$HOME/respaldos_senaletica}"   # fuera del repositorio
RETENER="${RETENER_DIAS:-14}"
SUDO="sudo"; [ "$(id -u)" -eq 0 ] && SUDO=""

umask 077                                              # archivos legibles solo por su dueño
mkdir -p "$DESTINO"
SELLO="$(date +%Y%m%d_%H%M%S)"
ARCHIVO="$DESTINO/${DB}_${SELLO}.sql.gz"

# --single-transaction: copia consistente sin bloquear la base mientras la API trabaja.
$SUDO mysqldump --single-transaction --routines --default-character-set=utf8mb4 "$DB" | gzip > "$ARCHIVO"
gzip -t "$ARCHIVO"                                     # verifica que el archivo no esté dañado
echo "Base respaldada:  $ARCHIVO ($(du -h "$ARCHIVO" | cut -f1))"

# Adjuntos (los archivos viven en disco, no en MySQL): respaldar junto con la base.
if [ -n "${UPLOAD_DIR:-}" ] && [ -d "$UPLOAD_DIR" ]; then
  ADJ="$DESTINO/adjuntos_${SELLO}.tar.gz"
  tar -czf "$ADJ" -C "$UPLOAD_DIR" .
  echo "Adjuntos respaldados: $ADJ ($(du -h "$ADJ" | cut -f1))"
fi

# Retención: borra respaldos más antiguos que RETENER días.
find "$DESTINO" -maxdepth 1 \( -name "${DB}_*.sql.gz" -o -name "adjuntos_*.tar.gz" \) -mtime +"$RETENER" -delete
