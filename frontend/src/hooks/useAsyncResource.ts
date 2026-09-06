import { useEffect, useState } from 'react'

interface State<T> {
  data: T | null
  loading: boolean
  error: Error | null
}

export interface AsyncResource<T> extends State<T> {
  /** Vuelve a ejecutar `load()` con la misma clave. */
  reload: () => void
}

/**
 * Ejecuta `load()` cada vez que cambia `key` y expone `{ data, loading, error }`.
 * El "sistema externo" que sincroniza este efecto es nuestra API HTTP.
 *
 * Al cambiar `key` reinicia el estado durante el render (patrón recomendado de
 * "ajustar estado cuando cambia una prop"), no con un efecto.
 */
export function useAsyncResource<T>(load: () => Promise<T>, key: string): AsyncResource<T> {
  const [state, setState] = useState<State<T>>({ data: null, loading: true, error: null })
  const [trackedKey, setTrackedKey] = useState(key)
  const [nonce, setNonce] = useState(0)

  if (key !== trackedKey) {
    setTrackedKey(key)
    setState({ data: null, loading: true, error: null })
  }

  useEffect(() => {
    let cancelled = false
    load()
      .then((data) => {
        if (!cancelled) setState({ data, loading: false, error: null })
      })
      .catch((error: unknown) => {
        if (!cancelled) setState({ data: null, loading: false, error: error as Error })
      })
    return () => {
      cancelled = true
    }
    // `load` se recrea en cada render; la dependencia real es `key` (+ `nonce`).
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key, nonce])

  function reload() {
    setState((s) => ({ ...s, loading: true }))
    setNonce((n) => n + 1)
  }

  return { ...state, reload }
}
