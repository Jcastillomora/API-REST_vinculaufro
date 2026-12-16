# Utiliza una imagen base de Python
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Establece el directorio de trabajo dentro del contenedor
WORKDIR /API-REST_vinculaufro

# Copia el archivo de requerimientos e instala las dependencias
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copia el código fuente de tu proyecto a la imagen
COPY . .

# Ejecuta el servidor Django
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]

#Instalar cron
RUN apt-get update && apt-get install -y cron
