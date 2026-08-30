# frontend/Dockerfile
FROM node:22-slim

WORKDIR /app

COPY package*.json .           
# mismo patrón de caché: deps antes que código
RUN npm install

COPY . .

EXPOSE 5173

# El "--" pasa el flag a Vite. --host lo publica en 0.0.0.0 (mismo motivo
# que en el backend: ser accesible desde fuera del contenedor).
CMD ["npm", "run", "dev", "--", "--host"]