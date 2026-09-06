/// <reference types="vite/client" />

interface ImportMetaEnv {
  /** Base de NUESTRA API. En el navegador (host) es http://localhost:8000,
   *  nunca el hostname interno de Docker. */
  readonly VITE_API_URL: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}
