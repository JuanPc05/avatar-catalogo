import { listReviews } from '../api'
import type { Paged, Review } from '../api/types'
import { useAsyncResource } from './useAsyncResource'

interface Result {
  data: Paged<Review> | null
  loading: boolean
  error: Error | null
  /** Vuelve a pedir la página actual (p. ej. tras publicar una reseña). */
  refetch: () => void
}

export function useReviews(id: string, page: number): Result {
  const { data, loading, error, reload } = useAsyncResource(
    () => listReviews(id, page),
    `${id}:${page}`,
  )
  return { data, loading, error, refetch: reload }
}
