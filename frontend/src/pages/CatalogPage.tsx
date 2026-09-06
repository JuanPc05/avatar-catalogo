import { useMemo, useState } from 'react'
import type {
  CharacterListItem,
  ListCharactersParams,
  SortDirection,
  SortField,
} from '../api/types'
import { CharacterCard } from '../components/CharacterCard'
import { Pagination } from '../components/Pagination'
import { EmptyState, ErrorState, Loading } from '../components/states'
import { useCharacters } from '../hooks/useCharacters'
import { useDebounced } from '../hooks/useDebounced'
import { errorMessage } from '../lib/errorMessage'
import styles from './CatalogPage.module.css'

const PAGE_SIZE = 12

const NATIONS = ['Water', 'Earth', 'Fire', 'Air'] as const
const NATION_LABEL: Record<(typeof NATIONS)[number], string> = {
  Water: 'Tribu Agua',
  Earth: 'Reino Tierra',
  Fire: 'Nación del Fuego',
  Air: 'Nómadas del Aire',
}

type SortOption = `${SortField}-${SortDirection}`
const SORT_OPTIONS: ReadonlyArray<{ value: SortOption; label: string }> = [
  { value: 'name-asc', label: 'Nombre (A–Z)' },
  { value: 'name-desc', label: 'Nombre (Z–A)' },
  { value: 'avg_rating-desc', label: 'Mejor valorados' },
  { value: 'avg_rating-asc', label: 'Peor valorados' },
]

export function CatalogPage() {
  const [name, setName] = useState('')
  const [affiliation, setAffiliation] = useState('')
  const [sort, setSort] = useState<SortOption>('name-asc')
  const [page, setPage] = useState(1)

  const debouncedName = useDebounced(name, 300)

  // Cambiar cualquier filtro vuelve a la primera página (sin efecto: se hace
  // en el mismo manejador que cambia el filtro).
  function changeName(value: string) {
    setName(value)
    setPage(1)
  }
  function changeAffiliation(value: string) {
    setAffiliation(value)
    setPage(1)
  }
  function changeSort(value: SortOption) {
    setSort(value)
    setPage(1)
  }

  const params = useMemo<ListCharactersParams>(() => {
    const [sortField, sortDirection] = sort.split('-') as [SortField, SortDirection]
    return {
      name: debouncedName.trim() || undefined,
      affiliation: affiliation || undefined,
      sort_field: sortField,
      sort_direction: sortDirection,
      page,
      page_size: PAGE_SIZE,
    }
  }, [debouncedName, affiliation, sort, page])

  const { data, loading, error } = useCharacters(params)

  return (
    <div className={styles.page}>
      <header className={styles.header}>
        <h1 className={styles.title}>Catálogo de personajes</h1>
        <p className={styles.subtitle}>
          Explora el elenco de Avatar y deja tu reseña.
        </p>
      </header>

      <form className={styles.controls} role="search" onSubmit={(e) => e.preventDefault()}>
        <label className={styles.control}>
          <span className={styles.controlLabel}>Buscar</span>
          <input
            className={styles.input}
            type="search"
            value={name}
            onChange={(e) => changeName(e.target.value)}
            placeholder="Nombre del personaje"
          />
        </label>

        <label className={styles.control}>
          <span className={styles.controlLabel}>Nación</span>
          <select
            className={styles.select}
            value={affiliation}
            onChange={(e) => changeAffiliation(e.target.value)}
          >
            <option value="">Todas</option>
            {NATIONS.map((n) => (
              <option key={n} value={n}>
                {NATION_LABEL[n]}
              </option>
            ))}
          </select>
        </label>

        <label className={styles.control}>
          <span className={styles.controlLabel}>Ordenar</span>
          <select
            className={styles.select}
            value={sort}
            onChange={(e) => changeSort(e.target.value as SortOption)}
          >
            {SORT_OPTIONS.map((o) => (
              <option key={o.value} value={o.value}>
                {o.label}
              </option>
            ))}
          </select>
        </label>
      </form>

      <CatalogResults
        loading={loading}
        error={error}
        items={data?.items ?? null}
        total={data?.total ?? 0}
        page={page}
        onPageChange={setPage}
      />
    </div>
  )
}

interface ResultsProps {
  loading: boolean
  error: Error | null
  items: CharacterListItem[] | null
  total: number
  page: number
  onPageChange: (page: number) => void
}

function CatalogResults({ loading, error, items, total, page, onPageChange }: ResultsProps) {
  if (loading && items === null) return <Loading label="Cargando personajes…" />
  if (error) {
    return (
      <ErrorState message={errorMessage(error, 'No se pudieron cargar los personajes.')} />
    )
  }
  if (items && items.length === 0) {
    return (
      <EmptyState
        title="Aún no hay personajes"
        hint="Cuando el administrador importe personajes desde la fuente externa, aparecerán aquí."
      />
    )
  }
  if (!items) return null

  return (
    <>
      <ul className={styles.grid}>
        {items.map((character) => (
          <li key={character.id}>
            <CharacterCard character={character} />
          </li>
        ))}
      </ul>
      <Pagination
        page={page}
        pageSize={PAGE_SIZE}
        total={total}
        onPageChange={onPageChange}
      />
    </>
  )
}
