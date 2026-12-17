# CLAUDE.md

Este archivo guía a Claude Code al trabajar en este repositorio.

## Idioma

- **Responde siempre en español**, incluidas explicaciones, resúmenes, preguntas y mensajes de error que redactes.
- Escribe en español los comentarios de código, los mensajes de commit, las descripciones de PR y la documentación.
- Los nombres de modelos, campos y variables ya están en español (`Academico`, `fecha_actualizacion`, `año_inicio`): mantén esa convención en el código nuevo.

## Descripción del proyecto

API REST de **VinculaUFRO** (Universidad de La Frontera) construida con Django 5.2 LTS y Django REST Framework. Expone datos de académicos, publicaciones y proyectos para que sistemas externos los **lean** mediante autenticación por token. La API es de solo lectura: los datos se cargan desde el admin, importando archivos CSV o Excel con django-import-export.

- Instancia de producción: https://srv-vincula.ufro.cl/api/v1/ (dominio `srv-vincula.ufro.cl`). Tiene una base de datos con muchos registros reales: nunca la sobrescribas ni la borres, y respáldala antes de cualquier despliegue.
- Base de datos: SQLite. En Docker está en `./data/db.sqlite3`; la ruta se define con `SQLITE_PATH`.
- Python 3.11 (imagen `python:3.11-slim`)

## Estructura

```
vincula_ufro/        Configuración (settings leído desde variables de entorno, urls, wsgi/asgi)
api/                 Única app: modelos, serializers, vistas, rutas, admin, tests
  models.py          Academico, Publicaciones, Proyectos
  serializer.py      Serializers DRF (AcademicoResponseSerializer excluye el email)
  views.py           ReadOnlyModelViewSets y vista de detalle por email
  urls.py            DefaultRouter + ruta academico/<email>/
  resource.py        Recursos de django-import-export
  admin.py           Admin con ImportExportModelAdmin
  tests.py           Tests de autenticación, solo lectura, filtros y paginación
caddy/Caddyfile      Proxy inverso con HTTPS, cabeceras de seguridad y bloqueo de rutas
scripts/respaldo.sh  Respaldo de la base con django-dbbackup (se programa con cron en el host)
.github/workflows/   CI: check --deploy, migraciones, tests y pip-audit
```

## Endpoints

| Ruta | Descripción |
|------|-------------|
| `api/v1/academicos/` | Lista y detalle. `?email=` devuelve un solo objeto sin el campo email (404 si no existe); es un contrato con los consumidores, no lo cambies |
| `api/v1/academico/<email>/` | Detalle por email (si hay duplicados, toma el primero por identificador) |
| `api/v1/publicaciones/` | Filtros `?fecha_actualizacion__gte=` y `?fecha_actualizacion__lte=` (django-filter; una fecha inválida da 400) |
| `api/v1/proyectos/` | Mismos filtros |
| `api-token-auth/` | Obtiene el token (POST con `username` y `password`) |
| `docs/`, `api/schema/` | Swagger y esquema OpenAPI 3 con drf-spectacular (requieren autenticación) |
| `admin/` | Admin de Django, con importación y exportación de datos |

- Paginación opcional con `LimitOffsetPagination`: sin `?limit=` la respuesta sigue siendo una lista completa.
- Throttling por token y anónimo, configurable con `THROTTLE_USER` y `THROTTLE_ANON`.

## Comandos habituales

```bash
# Desarrollo local (DEBUG se activa por variable de entorno)
pip install -r requirements.txt
DEBUG=True python manage.py runserver

python manage.py makemigrations api      # tras cambiar modelos
python manage.py test api                # tests
python manage.py check --deploy          # revisión de seguridad
python manage.py drf_create_token <usuario>
python manage.py dbbackup                # respaldo manual

# Docker (en el servidor es docker-compose v1, con guion; en local puede ser `docker compose`)
docker-compose up -d --build
docker-compose logs -f web
docker-compose exec web python manage.py migrate
```

## Despliegue

- `web` corre gunicorn como usuario no-root. Solo se monta `./data` (base y respaldos); el código y los estáticos van dentro de la imagen, porque `collectstatic` se ejecuta en el build y `static/` ya no se versiona en git.
- El puerto 8000 se publica solo en `127.0.0.1`; el acceso externo es por Caddy (HTTPS).
- Variables de entorno: ver `.env.example`. `.env` nunca debe subirse al repositorio.
- Para migrar desde el despliegue antiguo, en el que la base estaba en la raíz del proyecto, sigue la sección correspondiente del README.

## Consideraciones

- No modifiques las migraciones existentes: crea migraciones nuevas.
- Mantén la API de solo lectura salvo que se pida explícitamente lo contrario.
- No cambies el formato de las respuestas sin coordinarlo, porque hay sistemas externos que dependen de él.
- Antes de subir dependencias, ejecuta los tests y `pip-audit -r requirements.txt`.
- Haz cambios en settings o en infraestructura con cuidado, porque el proyecto está en producción.
