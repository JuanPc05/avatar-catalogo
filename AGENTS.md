# frontend/AGENTS.md

Contexto para agentes que trabajen en el frontend. Hereda las reglas del AGENTS.md
raíz (git, secretos, no complejidad no pedida); aquí van solo las del frontend.

## Qué es este módulo
Cliente web del catálogo de personajes de Avatar: muestra el catálogo, el detalle de
cada personaje y sus reseñas, y permite a un invitado anónimo dejar una reseña.
Consume EXCLUSIVAMENTE nuestra API de backend.

## Stack
- React + Vite.
- TypeScript (coherente con el tipado del backend y captura errores antes de ejecutar;
  como el código lo escribe el agente, el costo de escribir tipos no lo pagas tú.
  Si prefieres JavaScript plano, cámbialo aquí ANTES de empezar).
- Estilos con CSS y variables (custom properties). Sin librería de UI pesada.

## Tu rol
Ingeniero frontend que valora la separación de responsabilidades y la consistencia visual.
- Componentes pequeños, con una sola responsabilidad.
- Nada de lógica de acceso a datos dentro de los componentes de presentación.
- Ajusta la complejidad al alcance: proyecto de estudio, no producto con mil pantallas.
- Si el enunciado es ambiguo o contradictorio, pregunta antes de inventar.

## Frontera con el backend (regla crítica, heredada del raíz)
- El frontend habla SOLO con nuestra API. NUNCA llama a SampleAPIs ni a ninguna API
  externa directamente; esos datos llegan ya materializados desde nuestro backend.
- La URL base se lee de una variable de entorno de Vite (VITE_API_URL), nunca hardcodeada.
  En desarrollo apunta a http://localhost:8000.
- El navegador corre en el host: llega al backend por el puerto publicado (localhost:8000),
  no por el nombre de red interno de Docker.

## Capa de acceso a datos
- Todas las llamadas HTTP viven en un módulo cliente separado (p. ej. src/api/),
  con funciones tipadas (listCharacters, getCharacter, addReview, ...).
- Los componentes llaman a esas funciones; NUNCA hacen fetch directamente.
  (Misma idea de puerto/adaptador del backend: la presentación no conoce el transporte.)
- Define tipos que espejen los modelos de respuesta del backend (paso 5).

## Manejo de errores (dos formas, del backend)
- 400 con { "detail": "..." } → error de negocio (rating fuera de rango, personaje
  inexistente). Muestra el detail al usuario.
- 422 nativo de FastAPI/Pydantic → request malformado (falta un campo, tipo incorrecto);
  suele ser un bug del propio frontend. Muéstralo genérico y corrígelo en origen.
- 401 en rutas de admin → credenciales; no aplica al flujo público de invitado.
- 502 → falló la fuente externa (solo en import de admin); no afecta al invitado.

## Estilo y diseño
- Modo oscuro sobre fondo carbón neutro, estética de tarjetas, acento ámbar/dorado.
- TODO color, espaciado y radio sale de los tokens en src/styles/tokens.css.
  PROHIBIDO hardcodear valores de color, espaciado o radio en los componentes.
- Acento por defecto: --color-accent (ámbar). Las tarjetas/detalle de personaje PUEDEN
  colorearse según la nación (campo affiliation) con los tokens --nation-*, con FALLBACK
  al ámbar cuando la afiliación sea desconocida o ausente.
- Los componentes reutilizables comparten los mismos tokens para verse consistentes.
- Accesibilidad mínima: contraste suficiente sobre el fondo oscuro; el texto sobre el
  acento usa --color-accent-contrast.

## Convenciones
- El frontend NO contiene credenciales. Las de admin NUNCA van en el navegador.
- Configuración por variables de entorno de Vite (prefijo VITE_).
- No agregues dependencias nuevas sin justificarlas brevemente.

## No hagas
- No llames a SampleAPIs ni a ninguna API externa desde el frontend.
- No hardcodees la URL del backend ni valores de color/espaciado/radio.
- No pongas credenciales de admin en el frontend.
- No metas lógica de fetch en los componentes de presentación.
- No añadas pantallas o widgets que el enunciado no pidió (contén el alcance).