FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Usuario sin privilegios (UID configurable para que coincida con el dueño de ./data en el host)
ARG APP_UID=1000
RUN useradd --uid ${APP_UID} --create-home --shell /usr/sbin/nologin app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

# Los estáticos se generan en la imagen (ya no se versionan en git)
RUN SECRET_KEY=solo-para-collectstatic python manage.py collectstatic --noinput \
    && mkdir -p /app/data/backups \
    && chown -R app:app /app/data

USER app

EXPOSE 8000

ENTRYPOINT ["sh", "/app/scripts/entrypoint.sh"]

CMD ["gunicorn", "vincula_ufro.wsgi:application", \
     "--bind", "0.0.0.0:8000", \
     "--workers", "3", \
     "--timeout", "60", \
     "--access-logfile", "-"]
