/**
 * Cliente HTTP base: centraliza la URL, el fetch, el parseo de JSON y la
 * traducción de errores. NINGÚN componente hace fetch; todo pasa por aquí.
 *
 * Contrato de errores del backend:
 *  - 400 con { detail }  -> BusinessError: regla de negocio; el detail se muestra.
 *  - 404                 -> NotFoundError.
 *  - 422                 -> GenericError: request malformado (bug nuestro).
 *  - 5xx / red / JSON ilegible -> GenericError.
 */

const BASE_URL: string = import.meta.env.VITE_API_URL

if (!BASE_URL) {
  // Sin URL no hay app. Ruidoso en consola, pero no rompemos el import.
  console.error(
    'VITE_API_URL no está definida. Crea frontend/.env con VITE_API_URL=http://localhost:8000',
  )
}

export class ApiError extends Error {
  readonly status: number
  constructor(message: string, status: number) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

/** 400: el `detail` es apto para mostrar al usuario tal cual. */
export class BusinessError extends ApiError {
  constructor(detail: string) {
    super(detail, 400)
    this.name = 'BusinessError'
  }
}

/** 404: recurso inexistente. */
export class NotFoundError extends ApiError {
  constructor(message = 'Recurso no encontrado.') {
    super(message, 404)
    this.name = 'NotFoundError'
  }
}

/** 422 / 5xx / red / respuesta ilegible: no se muestra el mensaje crudo. */
export class GenericError extends ApiError {
  constructor(message = 'Algo salió mal. Inténtalo de nuevo.', status = 0) {
    super(message, status)
    this.name = 'GenericError'
  }
}

export type QueryValue = string | number | boolean | undefined | null

interface RequestOptions {
  method?: string
  query?: Record<string, QueryValue>
  body?: unknown
}

export async function request<T>(path: string, opts: RequestOptions = {}): Promise<T> {
  const url = new URL(path, BASE_URL)
  for (const [key, value] of Object.entries(opts.query ?? {})) {
    if (value !== undefined && value !== null && value !== '') {
      url.searchParams.set(key, String(value))
    }
  }

  const hasBody = opts.body !== undefined
  let response: Response
  try {
    response = await fetch(url, {
      method: opts.method ?? 'GET',
      headers: hasBody ? { 'Content-Type': 'application/json' } : undefined,
      body: hasBody ? JSON.stringify(opts.body) : undefined,
    })
  } catch {
    throw new GenericError('No se pudo conectar con el servidor.')
  }

  if (response.status === 204) {
    return undefined as T
  }

  if (response.ok) {
    try {
      return (await response.json()) as T
    } catch {
      throw new GenericError('El servidor devolvió una respuesta ilegible.')
    }
  }

  if (response.status === 400) {
    throw new BusinessError((await readDetail(response)) ?? 'Solicitud inválida.')
  }
  if (response.status === 404) {
    throw new NotFoundError()
  }
  if (response.status === 422) {
    throw new GenericError('La solicitud tenía un formato inválido.', 422)
  }
  throw new GenericError('El servidor respondió con un error.', response.status)
}

async function readDetail(response: Response): Promise<string | null> {
  try {
    const data: unknown = await response.json()
    if (
      data &&
      typeof data === 'object' &&
      'detail' in data &&
      typeof (data as { detail: unknown }).detail === 'string'
    ) {
      return (data as { detail: string }).detail
    }
  } catch {
    /* cae al null */
  }
  return null
}
