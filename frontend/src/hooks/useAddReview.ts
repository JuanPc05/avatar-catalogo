import { useCallback, useState } from 'react'
import { addReview } from '../api'
import type { NewReview } from '../api/types'

interface Result {
  /** Envía la reseña. Devuelve `true` si el backend respondió 201. */
  submit: (payload: NewReview) => Promise<boolean>
  submitting: boolean
  /** Último error de envío: `BusinessError` (400) o `GenericError`. */
  error: Error | null
  clearError: () => void
}

/** Acceso a datos para crear una reseña; la vista no llama a la API. */
export function useAddReview(characterId: string): Result {
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState<Error | null>(null)

  const submit = useCallback(
    async (payload: NewReview): Promise<boolean> => {
      setSubmitting(true)
      setError(null)
      try {
        await addReview(characterId, payload)
        return true
      } catch (err) {
        setError(err as Error)
        return false
      } finally {
        setSubmitting(false)
      }
    },
    [characterId],
  )

  const clearError = useCallback(() => setError(null), [])

  return { submit, submitting, error, clearError }
}
