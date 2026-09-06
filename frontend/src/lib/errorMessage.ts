import { BusinessError } from '../api'

/**
 * Texto de error para el usuario. Un `BusinessError` (400) trae un `detail`
 * pensado para mostrarse; cualquier otro error usa el `fallback` genérico.
 */
export function errorMessage(error: Error | null | undefined, fallback: string): string {
  if (error instanceof BusinessError) return error.message
  return fallback
}
