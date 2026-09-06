import { useState } from 'react'
import type { FormEvent } from 'react'
import type { NewReview } from '../api/types'
import { RatingStars } from './RatingStars'
import styles from './ReviewForm.module.css'

interface ReviewFormProps {
  /** Envía la reseña. Devuelve `true` si el backend aceptó (201). */
  onSubmit: (payload: NewReview) => Promise<boolean>
  submitting: boolean
  /** Mensaje de error del servidor (400 -> detail; genérico en otros casos). */
  serverError: string | null
  onDismissServerError: () => void
}

/**
 * Formulario de reseña. NO hace fetch: delega en `onSubmit`. Valida solo
 * "no vacíos" en cliente; el backend es la fuente de verdad.
 */
export function ReviewForm({
  onSubmit,
  submitting,
  serverError,
  onDismissServerError,
}: ReviewFormProps) {
  const [alias, setAlias] = useState('')
  const [rating, setRating] = useState(0)
  const [body, setBody] = useState('')
  const [localError, setLocalError] = useState<string | null>(null)

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()
    setLocalError(null)
    onDismissServerError()

    if (!alias.trim() || !body.trim()) {
      setLocalError('Escribe un alias y el texto de la reseña.')
      return
    }
    if (rating < 1) {
      setLocalError('Elige una valoración de 1 a 5.')
      return
    }

    const ok = await onSubmit({
      author_alias: alias.trim(),
      rating,
      body: body.trim(),
    })
    if (ok) {
      setAlias('')
      setRating(0)
      setBody('')
    }
  }

  return (
    <form className={styles.form} onSubmit={handleSubmit} noValidate>
      <h3 className={styles.title}>Deja tu reseña</h3>

      <label className={styles.field}>
        <span className={styles.label}>Alias</span>
        <input
          className={styles.input}
          type="text"
          value={alias}
          maxLength={40}
          onChange={(e) => setAlias(e.target.value)}
          placeholder="Cómo quieres firmar"
        />
      </label>

      <div className={styles.field}>
        <span className={styles.label}>Valoración</span>
        <RatingStars interactive value={rating} onChange={setRating} size="lg" />
      </div>

      <label className={styles.field}>
        <span className={styles.label}>Reseña</span>
        <textarea
          className={styles.textarea}
          value={body}
          rows={4}
          maxLength={2000}
          onChange={(e) => setBody(e.target.value)}
          placeholder="¿Qué te pareció el personaje?"
        />
      </label>

      {(localError || serverError) && (
        <p className={styles.error} role="alert">
          {localError ?? serverError}
        </p>
      )}

      <button type="submit" className={styles.submit} disabled={submitting}>
        {submitting ? 'Publicando…' : 'Publicar reseña'}
      </button>
    </form>
  )
}
