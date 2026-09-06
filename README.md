# Catálogo Avatar

Catálogo de personajes de *Avatar: The Last Airbender* con reseñas anónimas.
Proyecto de estudio centrado en **arquitectura hexagonal**, separación de
responsabilidades y **orquestación de contenedores** con Docker.

El catálogo se puebla desde una API externa (SampleAPIs) mediante un rol de
administrador, se materializa en base de datos propia, y cualquier visitante
puede navegar los personajes y dejar reseñas anónimas.

> **Estado:** Fase 1 completa (rebanada de personajes), funcionando en local.
> El despliegue público queda fuera de alcance por decisión de diseño (proyecto
> de estudio con contenido de terceros).

## Stack

- **Frontend:** React + Vite + TypeScript
- **Backend:** Python 3.12 + FastAPI (arquitectura hexagonal)
- **Base de datos:** MariaDB
- **Infraestructura:** Docker + Docker Compose
- **Fuente de datos:** [SampleAPIs — Avatar](https://sampleapis.com/api-list/avatar)

## Arquitectura

Monorepo con un backend monolítico-modular, un frontend y su base de datos,
orquestados como contenedores. El diseño sigue la **regla de dependencia**: el
núcleo no conoce los frameworks; la infraestructura depende del núcleo, nunca al revés.

### Backend (hexagonal)

- `domain/` — entidades (`Character`, `Review`) y value objects (`Rating`,
  `AuthorAlias`). Python puro, sin frameworks. El corazón del sistema.
- `application/` — puertos (contratos), DTOs y casos de uso. Orquesta el dominio
  sin conocer la tecnología concreta.
- `adapters/outbound/` — implementaciones reales: repositorios MariaDB, read model
  (CQRS ligero) y el cliente de SampleAPIs (capa anticorrupción).
- `adapters/inbound/` — routers FastAPI, esquemas Pydantic, traducción de
  excepciones de dominio a HTTP y autenticación del admin.
- `main.py` — arranque y cableado por inyección de dependencias.

Principios aplicados: separación comando/consulta (el promedio y los filtros se
calculan en la capa de datos), identidad canónica (`external_id`) para deduplicar,
y capa anticorrupción que aísla el JSON externo del dominio.

### Frontend (capas espejo)

- `api/` — único punto de acceso HTTP al backend (tipado, taxonomía de errores).
- `hooks/` — orquestación de datos y estados de carga/error.
- `components/` y `pages/` — presentación pura; no hacen fetch directo.
- `styles/tokens.css` — sistema de tokens de diseño (única fuente de color,
  espaciado, radios y efectos). Ningún componente hardcodea estos valores.

## Modelo de actores

- **Administrador** (autenticado): importa personajes desde SampleAPIs y modera reseñas.
- **Invitado** (anónimo): navega el catálogo y deja reseñas sin necesidad de cuenta.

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
   # edita .env: contraseñas de la BD, credenciales de admin, FRONTEND_ORIGIN
```
3. Levanta los servicios:
```bash
   docker compose up --build
```

### Acceso

- **Frontend:** http://localhost:5173
- **API + documentación interactiva (Swagger):** http://localhost:8000/docs

> Accede siempre por `localhost` (no por `127.0.0.1` ni por la IP interna del
> contenedor): CORS está configurado para los orígenes permitidos en `FRONTEND_ORIGIN`.

## Cargar personajes (primer uso)

La base arranca vacía. El catálogo se puebla desde el rol de administrador:

1. Abre http://localhost:8000/docs y autentícate con las credenciales de admin del `.env`.
2. Usa `GET /admin/source/search` para explorar personajes disponibles en SampleAPIs.
3. Usa `POST /admin/characters` con un `external_id` para importar cada uno.
4. Recarga el frontend: los personajes aparecerán en el catálogo.

## Variables de entorno

Ver `.env.example` para la lista completa. Las obligatorias hacen que el backend
falle al arrancar si faltan (fail-fast). Los secretos nunca se comitean: `.env`
está en `.gitignore`; `.env.example` es la plantilla versionada.

## Tests

- **Unitarios** (dominio, casos de uso, componentes): corren sin infraestructura.
  - Backend: `pytest` (con las dependencias de desarrollo instaladas).
  - Frontend: `npm test` (Vitest).
- **Integración** (persistencia): requieren MariaDB; se omiten (skip) si no está
  disponible `TEST_DATABASE_URL`.

## Estructura del repositorio

avatar-catalogo/
├── backend/ # API FastAPI (hexagonal)
├── frontend/ # cliente React + Vite
├── docker-compose.yml
├── .env.example
└── README.md


## Estado y alcance

**Implementado (Fase 1):** catálogo de personajes, importación desde fuente
externa con materialización local, reseñas anónimas con valoración promedio,
búsqueda / filtro por nación / orden / paginación, y diseño con sistema de tokens.

**Fuera de alcance actual:** despliegue público, vista de administración en la
interfaz, episodios como segundo tipo reseñable, y el módulo de cuestionarios.

## Créditos

Datos de personajes: [SampleAPIs](https://sampleapis.com). *Avatar: The Last
Airbender* y sus personajes pertenecen a sus respectivos titulares; este es un
proyecto educativo sin fines comerciales.