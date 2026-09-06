import styles from './states.module.css'

/** Estados reutilizables para cualquier vista con datos. */

export function Loading({ label = 'Cargando…' }: { label?: string }) {
  return (
    <div className={styles.state} role="status" aria-live="polite">
      <span className={styles.spinner} aria-hidden="true" />
      <p className={styles.text}>{label}</p>
    </div>
  )
}

export function ErrorState({
  message = 'Algo salió mal.',
  onRetry,
}: {
  message?: string
  onRetry?: () => void
}) {
  return (
    <div className={`${styles.state} ${styles.error}`} role="alert">
      <p className={styles.text}>{message}</p>
      {onRetry && (
        <button type="button" className={styles.retry} onClick={onRetry}>
          Reintentar
        </button>
      )}
    </div>
  )
}

export function EmptyState({
  title,
  hint,
}: {
  title: string
  hint?: string
}) {
  return (
    <div className={styles.state}>
      <p className={styles.emptyTitle}>{title}</p>
      {hint && <p className={styles.text}>{hint}</p>}
    </div>
  )
}
