# backend/Dockerfile
FROM python:3.12-slim          
# base ligera

WORKDIR /app

# Copiamos SOLO requirements primero: si el código cambia pero las deps no,
# Docker reutiliza esta capa cacheada y no reinstala todo. (Orden = velocidad.)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .                       
# el resto del código (en dev lo sobreescribe el bind mount)

EXPOSE 8000

# --host 0.0.0.0 es OBLIGATORIO: sin él, uvicorn escucha solo en 127.0.0.1
# DENTRO del contenedor y sería inalcanzable desde fuera. --reload es solo dev.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]