import styles from './Pagination.module.css'

interface PaginationProps {
  page: number
  pageSize: number
  total: number
  onPageChange: (page: number) => void
}

/** Prev / next a partir de total, page y page_size. Se oculta si sobra. */
export function Pagination({ page, pageSize, total, onPageChange }: PaginationProps) {
  const lastPage = Math.max(1, Math.ceil(total / pageSize))
  if (lastPage <= 1) return null

  return (
    <nav className={styles.nav} aria-label="Paginación">
      <button
        type="button"
        className={styles.button}
        disabled={page <= 1}
        onClick={() => onPageChange(page - 1)}
      >
        ← Anterior
      </button>
      <span className={styles.status}>
        Página {page} de {lastPage}
      </span>
      <button
        type="button"
        className={styles.button}
        disabled={page >= lastPage}
        onClick={() => onPageChange(page + 1)}
      >
        Siguiente →
      </button>
    </nav>
  )
}
