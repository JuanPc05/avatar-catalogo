# Avatar Catálogo

Catálogo de personajes de *Avatar: The Last Airbender* con reseñas anónimas.
Proyecto de estudio enfocado en arquitectura hexagonal, separación de
responsabilidades y orquestación de contenedores con Docker.

> Nota: proyecto en construcción. Fase actual: infraestructura y catálogo de personajes.

## Stack

- **Frontend:** React (Vite)
- **Backend:** Python (FastAPI)
- **Base de datos:** MariaDB
- **Infraestructura:** Docker + Docker Compose

## Requisitos

- Docker
- Docker Compose

No necesitas instalar Python, Node ni MariaDB en tu máquina: todo corre en contenedores.

## Cómo levantarlo

1. Clona el repositorio y entra a la carpeta:
```bash
   git clone <url-del-repo>
   cd avatar-catalogo
```
2. Crea tu archivo de variables de entorno a partir de la plantilla y complétalo:
```bash
   cp .env.example .env
   # edita .env y define las contraseñas
```
3. Levanta los servicios:
```bash
   docker compose up --build
```

## Dónde verlo

- Frontend: http://localhost:5173
- Documentación interactiva de la API (Swagger): http://localhost:8000/docs

## Estructura

- `backend/` — API en FastAPI, organizada en capas hexagonales (dominio, puertos, adaptadores)
- `frontend/` — cliente React
- `docker-compose.yml` — orquesta los tres contenedores