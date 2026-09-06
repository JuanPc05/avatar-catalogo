import { getCharacter } from '../api'
import type { CharacterDetail } from '../api/types'
import { useAsyncResource } from './useAsyncResource'

interface Result {
  data: CharacterDetail | null
  loading: boolean
  error: Error | null
}

/** Detalle de un personaje. El `error` puede ser `NotFoundError` (404). */
export function useCharacter(id: string): Result {
  const { data, loading, error } = useAsyncResource(() => getCharacter(id), id)
  return { data, loading, error }
}
