# API REST VinculaUFRO

API de **solo lectura** de la Universidad de La Frontera que expone datos de académicos, publicaciones y proyectos a sistemas externos. Está construida con Django 5.2 LTS y Django REST Framework. Los datos se cargan desde el admin de Django, importando archivos CSV o Excel.

## Endpoints

Todos requieren autenticación con la cabecera `Authorization: Token <token>`.

| Ruta | Descripción |
|------|-------------|
| `GET /api/v1/academicos/` | Lista de académicos. Con `?email=` devuelve un solo objeto sin el campo `email` (404 si no existe) |
| `GET /api/v1/academicos/<identificador>/` | Detalle por identificador |
| `GET /api/v1/academico/<email>/` | Detalle por email |
| `GET /api/v1/publicaciones/` | Lista de publicaciones |
| `GET /api/v1/proyectos/` | Lista de proyectos |
| `POST /api-token-auth/` | Obtiene el token enviando `username` y `password` |
| `GET /docs/` | Documentación interactiva (Swagger, OpenAPI 3) |
| `GET /api/schema/` | Esquema OpenAPI 3 en YAML |

**Filtros por fecha** (publicaciones y proyectos): `?fecha_actualizacion__gte=AAAA-MM-DD` y `?fecha_actualizacion__lte=AAAA-MM-DD`. Si la fecha no es válida, la API responde 400.

**Paginación opcional**: sin parámetros, las listas se devuelven completas. Con `?limit=100&offset=0` se devuelve `{count, next, previous, results}`.

**Límites de uso**: 5000 peticiones por hora por token y 30 por minuto sin autenticar. Se configuran con `THROTTLE_USER` y `THROTTLE_ANON`.

Ejemplo:

```bash
curl -H "Authorization: Token <token>" \
  "https://srv-vincula.ufro.cl/api/v1/publicaciones/?fecha_actualizacion__gte=2026-01-01"
```

## Desarrollo local

```bash
python -m venv venv && source venv/bin/activate   # en Windows: venv\Scripts\activate
pip install -r requirements.txt
export DEBUG=True                                  # en PowerShell: $env:DEBUG="True"
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Tests: `python manage.py test api`

## Despliegue (Docker)

> El servidor de producción usa `docker-compose` (v1, con guion). Si tu equipo tiene Compose v2, los mismos comandos se escriben `docker compose`.
>
> **Importante con docker-compose 1.29.2 y Docker Engine 25 o superior:** `docker-compose up -d --build` falla con `KeyError: 'ContainerConfig'` si el contenedor ya existe. Para actualizar, ejecuta siempre `docker-compose down` antes de `up`, o elimina solo el servicio web con `docker-compose rm -sf web`. La solución definitiva es instalar Compose v2 (`sudo apt install docker-compose-v2`) y usar `docker compose`.

1. Copia `.env.example` a `.env` y define `SECRET_KEY`.
2. `docker-compose up -d --build`
3. `docker-compose exec web python manage.py migrate`

El servicio `web` corre con gunicorn como usuario sin privilegios. Caddy recibe el tráfico en los puertos 80 y 443, gestiona HTTPS y reenvía a `web:8000`. Por defecto, el puerto 8000 solo es accesible desde el propio servidor.

**Transición del puerto 8000:** hay sistemas externos que llaman directamente a `http://<servidor>:8000`. Mientras se migran a `https://srv-vincula.ufro.cl`, agrega `WEB_PUERTO=8000` al `.env` para mantener el puerto abierto. Para saber quién lo usa, revisa `docker-compose logs web`: gunicorn registra la IP de cada petición. Las IPs `172.x` son de Caddy (HTTPS); cualquier otra IP entró directo por el puerto 8000. Cuando ya no aparezcan IPs externas, quita la línea del `.env` y ejecuta `docker-compose down && docker-compose up -d`.

La base SQLite vive en `./data/db.sqlite3`, montada en el contenedor como `/app/data`.

### Migración desde el despliegue anterior

Antes, la base estaba en la raíz del proyecto y el código se montaba como volumen. Para actualizar un servidor existente:

```bash
docker-compose down
mkdir -p data/backups
cp db.sqlite3 data/db.sqlite3.antes-de-migrar   # copia de seguridad
mv db.sqlite3 data/db.sqlite3
sudo chown -R 1000:1000 data                    # UID del usuario 'app' en el contenedor
docker-compose up -d --build
docker-compose exec web python manage.py migrate
```

- `git pull` no toca `db.sqlite3`, porque está en `.gitignore`. La única migración nueva (`0005`) solo amplía dos campos de texto y conserva los datos.
- Protección: si `data/db.sqlite3` no existe, el contenedor `web` no arranca y lo indica en `docker-compose logs web`. Así no se levanta la API con una base vacía. En una instalación desde cero, define `PERMITIR_BD_NUEVA=1` en `.env`.
- Para volver atrás: `git checkout <commit anterior>` y `mv data/db.sqlite3.antes-de-migrar db.sqlite3`.

Si el dueño de `data/` debe ser otro UID, construye con `docker-compose build --build-arg APP_UID=<uid>`.

### Respaldos

`scripts/respaldo.sh` ejecuta `python manage.py dbbackup --clean`. Guarda los respaldos en `./data/backups` y conserva los últimos 30. Para programarlo, agrega esta línea al crontab del servidor:

```
0 3 * * * /ruta/al/proyecto/scripts/respaldo.sh >> /var/log/vincula-respaldo.log 2>&1
```

Para restaurar: `docker-compose exec web python manage.py dbrestore`.

Copia también `data/backups` fuera del servidor periódicamente.
