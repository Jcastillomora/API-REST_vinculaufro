#!/bin/sh
# Respaldo de la base SQLite con django-dbbackup.
# Deja los archivos en ./data/backups y conserva los últimos DBBACKUP_CLEANUP_KEEP (30 por defecto).
#
# Programarlo en el crontab del servidor (crontab -e), por ejemplo a las 03:00:
#   0 3 * * * /ruta/al/proyecto/scripts/respaldo.sh >> /var/log/vincula-respaldo.log 2>&1
#
# Recomendado: copiar además ./data/backups a otro servidor o almacenamiento externo.
set -eu
cd "$(dirname "$0")/.."
# Usa "docker compose" (v2) si existe; si no, "docker-compose" (v1, el del servidor actual).
if docker compose version >/dev/null 2>&1; then
    COMPOSE="docker compose"
else
    COMPOSE="docker-compose"
fi
$COMPOSE exec -T web python manage.py dbbackup --clean
