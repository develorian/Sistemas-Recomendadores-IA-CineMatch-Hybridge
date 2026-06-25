# Usar una imagen oficial de Python optimizada
FROM python:3.11-slim

# Evitar que Python escriba archivos .pyc y asegurar buffer limpio de logs
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Instalar dependencias del sistema necesarias para compilar librerías de ML si fuese necesario
RUN apt-get update && apt-get install -y --no-install-recommends gcc g++ && rm -rf /var/lib/apt/lists/*

# Copiar e instalar requerimientos primero para aprovechar la caché de capas de Docker
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el código fuente completo del Backend
COPY . .

# Exponer el puerto nativo donde corre FastAPI
EXPOSE 8000

# Comando de arranque del servidor en producción
CMD ["python", "main.py"]
