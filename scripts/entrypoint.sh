#!/bin/sh
# Punto de entrada del contenedor web.
# Protección: si la base SQLite no existe, no arranca. Así se evita que Django cree
# una base vacía cuando se olvidó mover db.sqlite3 a ./data (ver README).
# Para crear una base nueva a propósito (instalación desde cero): PERMITIR_BD_NUEVA=1
set -eu

if [ -n "${SQLITE_PATH:-}" ] && [ ! -f "$SQLITE_PATH" ] && [ "${PERMITIR_BD_NUEVA:-0}" != "1" ]; then
    echo "ERROR: no existe la base de datos en $SQLITE_PATH." >&2
    echo "Si es una actualización, mueve db.sqlite3 a ./data/ (ver README)." >&2
    echo "Si es una instalación nueva, define PERMITIR_BD_NUEVA=1." >&2
    exit 1
fi

exec "$@"
