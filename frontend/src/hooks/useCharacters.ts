import { listCharacters } from '../api'
import type { CharacterListItem, ListCharactersParams, Paged } from '../api/types'
import { useAsyncResource } from './useAsyncResource'

interface Result {
  data: Paged<CharacterListItem> | null
  loading: boolean
  error: Error | null
}

/** Orquesta el listado de personajes. El fetch NO vive en la vista. */
export function useCharacters(params: ListCharactersParams): Result {
  // La clave serializa los parámetros: re-consulta solo cuando alguno cambia.
  const { data, loading, error } = useAsyncResource(
    () => listCharacters(params),
    JSON.stringify(params),
  )
  return { data, loading, error }
}
