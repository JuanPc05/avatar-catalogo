# backend/AGENTS.md

Contexto para agentes que trabajen en el backend. Hereda las reglas del AGENTS.md
raíz (git, secretos, convenciones globales); aquí van solo las del backend.

## Qué es este módulo
API del catálogo de personajes de Avatar con reseñas anónimas.
Python + FastAPI, arquitectura hexagonal (puertos y adaptadores). Persistencia en MariaDB.

## Regla de oro: la dependencia apunta hacia adentro
- `domain/` es PURO: no importa FastAPI, SQLAlchemy, httpx, Pydantic ni ningún adaptador.
- `application/` (casos de uso) depende solo de `domain/` y de los puertos.
- `adapters/` dependen del dominio y de los puertos; el dominio NUNCA depende de ellos.
- Si un archivo de `domain/` necesita importar un framework, la solución está mal planteada.

## Estructura
- `app/domain/`            entidades, value objects, puertos (Protocol/ABC). Sin I/O.
- `app/application/`       casos de uso; orquestan dominio + puertos.
- `app/adapters/inbound/`  routers de FastAPI (traducen HTTP ↔ caso de uso).
- `app/adapters/outbound/` repos MariaDB, read adapter, cliente de la API externa.
- `app/main.py`           arranque de FastAPI y cableado (DI con Depends).
- `app/config.py`         lee variables de entorno.

## Dominio
- Entidades (`Character`, `Review`) y value objects (`Rating`, `AuthorAlias`) son
  clases planas de Python, sin frameworks.
- Los VO se autovalidan al construirse (un `Rating` fuera de 1–5 no puede existir).
- Invariante de un solo agregado → dentro del dominio.
- Invariante que cruza agregados ("una reseña apunta a un personaje existente")
  → en el caso de uso de `application/`, NO dentro de la entidad.

## Puertos y adaptadores
- Los puertos se definen en dominio/aplicación como `Protocol` (o `ABC`).
- Los casos de uso dependen SIEMPRE del puerto, nunca de una clase concreta.
- Los adaptadores concretos se inyectan con `Depends` en `main.py`.
- Puertos de esta fase: CharacterRepositoryPort, ReviewRepositoryPort,
  CatalogReadPort, CatalogSourcePort.

## Persistencia
- Los modelos de SQLAlchemy viven en `adapters/outbound/`, NO en `domain/`.
  El modelo ORM no es la entidad de dominio; hay una función de mapeo entre ambos.
- El esquema se crea desde el código: create_all() al arranque en esta fase;
  Alembic cuando haya cambios de esquema. NUNCA a mano con SQL en la terminal.
- `characters.external_id` es UNIQUE (identidad canónica; respaldo a la dedup de la app).
- `avg_rating` y `review_count` NO son columnas: se calculan en el read adapter.

## Comando vs consulta (CQRS ligero)
- Escritura (importar personaje, agregar/borrar reseña) → repositorios + agregados + invariantes.
- Lectura (listar, detalle, reseñas) → CatalogReadPort, con SQL optimizado y DTOs de lectura;
  no reconstruye agregados.

## DTOs y frontera anticorrupción
- Los modelos de Pydantic son DTOs del borde HTTP en los routers; no se mezclan
  con las entidades de dominio.
- CatalogSourcePort devuelve DTOs neutrales nuestros, nunca el JSON crudo de SampleAPIs.
- La API externa se usa SOLO para importar (materializar en MariaDB). El camino de
  lectura del usuario JAMÁS llama a la API externa.

## Autenticación
- Un único admin desde entorno (ADMIN_USER / ADMIN_PASSWORD).
- Una dependencia de FastAPI protege SOLO el router de admin; las rutas públicas no la llevan.
- El dominio no sabe nada de autenticación.

## Convenciones
- Python 3.12, type hints obligatorios.
- Secretos y URLs (BD, API externa) se leen de entorno vía config.py; nunca hardcodeados.
- Tests con pytest; el dominio debe tener tests unitarios (es puro, es trivial testearlo).

## No hagas
- No importes adaptadores ni frameworks desde `domain/`.
- No pongas lógica de negocio en los routers.
- No mezcles modelos de Pydantic ni de SQLAlchemy con las entidades de dominio.
- No llames a la API externa en el camino de lectura del usuario.
- No agregues autenticación a las rutas públicas.