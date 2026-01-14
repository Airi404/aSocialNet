# Usa una imagen oficial de Python ligera
FROM python:3.12-slim

# Directorio de trabajo
WORKDIR /app

# Crear el archivo de requerimientos directamente o copiar el tuyo
COPY requirements.txt .

# Instalar las dependencias de Python
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el resto del proyecto
COPY . .

# Exponer el puerto por defecto de Django
EXPOSE 8000

# Comando para arrancar con Daphne (necesario para Channels/ASGI)
CMD ["daphne", "-b", "0.0.0.0", "-p", "8000", "config.asgi:application"]