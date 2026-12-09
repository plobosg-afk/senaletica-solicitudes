#!/usr/bin/env bash
# Prueba de restauración: carga un respaldo en una base SEPARADA y compara los datos
# con la original. No modifica la base de producción del laboratorio.
#
# Uso:   ./database/restaurar_prueba.sh RUTA/respaldo.sql.gz
# Variables opcionales: DB_NAME (origen), DB_PRUEBA (destino, debe ser distinta)
set -euo pipefail

ARCHIVO="${1:?Uso: $0 RUTA/respaldo.sql.gz}"
ORIGEN="${DB_NAME:-senaletica_solicitudes}"
PRUEBA="${DB_PRUEBA:-senaletica_restauracion}"
SUDO="sudo"; [ "$(id -u)" -eq 0 ] && SUDO=""

[ "$PRUEBA" != "$ORIGEN" ] || { echo "ERROR: la base de prueba debe ser distinta de la original"; exit 1; }
case "$PRUEBA" in senaletica_*) ;; *) echo "ERROR: el nombre de la base de prueba debe empezar con senaletica_"; exit 1;; esac
gzip -t "$ARCHIVO" || { echo "ERROR: el respaldo está dañado"; exit 1; }

$SUDO mysql -e "DROP DATABASE IF EXISTS \`$PRUEBA\`; CREATE DATABASE \`$PRUEBA\` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
gunzip -c "$ARCHIVO" | $SUDO mysql --default-character-set=utf8mb4 "$PRUEBA"

echo "Comparación de filas (original vs restaurada):"
fallo=0
for t in area usuario tipo_senal estado_solicitud solicitud adjunto historial_estado; do
  a=$($SUDO mysql -N -e "SELECT COUNT(*) FROM \`$ORIGEN\`.\`$t\`")
  b=$($SUDO mysql -N -e "SELECT COUNT(*) FROM \`$PRUEBA\`.\`$t\`")
  estado="OK"; [ "$a" = "$b" ] || { estado="DIFERENTE"; fallo=1; }
  printf "  %-18s %6s %6s  %s\n" "$t" "$a" "$b" "$estado"
done
[ "$fallo" -eq 0 ] && echo "Restauración verificada." || { echo "ERROR: hay diferencias"; exit 1; }
echo "Para borrar la base de prueba:  sudo mysql -e 'DROP DATABASE $PRUEBA;'"
