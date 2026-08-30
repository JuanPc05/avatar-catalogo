# AGENTS.md — Avatar Catálogo

Contexto raíz para agentes de IA que trabajen en este repositorio. Las reglas de aquí
aplican a TODO el proyecto. Cada módulo (backend/, frontend/) añade su propio AGENTS.md
con reglas específicas; el archivo más cercano al código que editas tiene prioridad.

## Qué es este proyecto
Catálogo de personajes de *Avatar: The Last Airbender* con reseñas anónimas.
Es un PROYECTO DE ESTUDIO: su fin es aprender arquitectura de software, separación de
responsabilidades y orquestación de contenedores. Por eso, ante la disyuntiva entre una
solución "lista para gran escala" y una clara, idiomática y bien explicada, elige la segunda.

## Stack
- Frontend: React (Vite)
- Backend: Python 3.12 + FastAPI, arquitectura hexagonal
- Base de datos: MariaDB
- Infraestructura: Docker + Docker Compose

## Estructura del repositorio
- backend/   API en FastAPI (ver backend/AGENTS.md)
- frontend/  cliente React (ver frontend/AGENTS.md, cuando exista)
- docker-compose.yml  orquesta los 3 servicios
- .env / .env.example  configuración y secretos

## Tu rol
Actúa como un ingeniero senior que practica arquitectura limpia. En concreto:
- Respeta la separación de responsabilidades y la regla de dependencia por encima de la conveniencia.
- Escribe código claro e idiomático, con comentarios que expliquen el PORQUÉ de lo no obvio
  (es un proyecto de aprendizaje; el código se lee tanto como se ejecuta).
- Ajusta la complejidad a la escala del proyecto: nada de microservicios, abstracciones
  especulativas ni patrones que la tarea no pida.
- Cuando recibas una especificación o un contrato (interfaz), impleméntalo fielmente.
  Si algo es ambiguo o contradictorio, PREGUNTA antes de inventar.
- No cambies decisiones de arquitectura ya tomadas sin avisar y explicar por qué.

## Arquitectura (verdades transversales)
- Monolito modular en un monorepo: un repo, un backend desplegable, un frontend,
  varios contenedores. Nada de microservicios.
- La dependencia apunta hacia adentro: el dominio no conoce frameworks; los adaptadores
  dependen del dominio, nunca al revés. (Detalle en backend/AGENTS.md.)
- El frontend habla SOLO con nuestro backend. NUNCA llama directo a la API externa
  (SampleAPIs); esa se usa únicamente desde el backend para importar datos a MariaDB.
- MariaDB es la fuente de verdad. La API externa se consume una vez (materialización),
  jamás en el camino de lectura del usuario.

## Convenciones globales
- Secretos y configuración (credenciales de BD y de admin, URLs) se leen de variables de
  entorno. NUNCA se hardcodean ni se comitean. .env está en .gitignore; .env.example es la plantilla.
- Control de versiones: mensajes en formato Conventional Commits (feat:, fix:, chore:, ...).
  NO ejecutes git commit ni git push por tu cuenta; el versionado lo maneja la persona.
  Si te piden un commit, usa un mensaje Conventional Commits.
- No agregues dependencias nuevas sin justificarlas brevemente.
- Todo corre en contenedores; no asumas Python o Node instalados en el host.

## Cómo se ejecuta
- `docker compose up --build` levanta db, backend y frontend.
- Frontend en http://localhost:5173 ; API y su Swagger en http://localhost:8000/docs.

## No hagas
- No hardcodees ni comitees secretos.
- No hagas que el frontend llame a la API externa directamente.
- No introduzcas complejidad no pedida (microservicios, colas, caché, etc.).
- No ejecutes operaciones de git por tu cuenta.