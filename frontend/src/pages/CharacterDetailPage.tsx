import type { CSSProperties } from 'react'
import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { NotFoundError } from '../api'
import type { NewReview, Review } from '../api/types'
import { Pagination } from '../components/Pagination'
import { RatingStars } from '../components/RatingStars'
import { ReviewForm } from '../components/ReviewForm'
import { ReviewItem } from '../components/ReviewItem'
import { EmptyState, ErrorState, Loading } from '../components/states'
import { useAddReview } from '../hooks/useAddReview'
import { useCharacter } from '../hooks/useCharacter'
import { useReviews } from '../hooks/useReviews'
import { affiliationToken } from '../lib/affiliationToken'
import { errorMessage } from '../lib/errorMessage'
import styles from './CharacterDetailPage.module.css'

const REVIEWS_PAGE_SIZE = 5

export function CharacterDetailPage() {
  const { id = '' } = useParams<{ id: string }>()
  const { data: character, loading, error } = useCharacter(id)

  if (loading) return <Loading label="Cargando personaje…" />
  if (error instanceof NotFoundError) {
    return (
      <div className={styles.page}>
        <BackLink />
        <EmptyState
          title="Personaje no encontrado"
          hint="Puede que el enlace sea antiguo o que el personaje ya no esté en el catálogo."
        />
      </div>
    )
  }
  if (error) {
    return (
      <div className={styles.page}>
        <BackLink />
        <ErrorState message={errorMessage(error, 'No se pudo cargar el personaje.')} />
      </div>
    )
  }
  if (!character) return null

  const accent = affiliationToken(character.affiliation)

  return (
    <div className={styles.page} style={{ '--accent': accent } as CSSProperties}>
      <BackLink />

      <header className={styles.hero}>
        <div className={styles.portrait}>
          {character.image_url ? (
            <img src={character.image_url} alt="" className={styles.portraitImg} />
          ) : (
            <div className={styles.portraitFallback} aria-hidden="true" />
          )}
        </div>

        <div className={styles.heroBody}>
          <h1 className={styles.name}>{character.name}</h1>
          {character.affiliation && (
            <p className={styles.affiliation}>{character.affiliation}</p>
          )}

          <div className={styles.ratingRow}>
            <RatingStars value={character.avg_rating} />
            <span className={styles.ratingValue}>
              {character.avg_rating != null
                ? `${character.avg_rating.toFixed(1)} / 5`
                : 'Sin reseñas todavía'}
            </span>
            {character.review_count > 0 && (
              <span className={styles.reviewCount}>
                {character.review_count}{' '}
                {character.review_count === 1 ? 'reseña' : 'reseñas'}
              </span>
            )}
          </div>

          {character.description.trim() && (
            <p className={styles.description}>{character.description}</p>
          )}
        </div>
      </header>

      <ReviewsSection characterId={character.id} />
    </div>
  )
}

function BackLink() {
  return (
    <Link to="/" className={styles.back}>
      ← Volver al catálogo
    </Link>
  )
}

function ReviewsSection({ characterId }: { characterId: string }) {
  const [page, setPage] = useState(1)
  const { data, loading, error, refetch } = useReviews(characterId, page)
  const { submit, submitting, error: submitError, clearError } = useAddReview(characterId)

  async function handleSubmit(payload: NewReview): Promise<boolean> {
    const ok = await submit(payload)
    if (ok) {
      setPage(1)
      refetch()
    }
    return ok
  }

  return (
    <section className={styles.reviews}>
      <h2 className={styles.reviewsTitle}>Reseñas</h2>

      <ReviewForm
        onSubmit={handleSubmit}
        submitting={submitting}
        serverError={
          submitError
            ? errorMessage(
                submitError,
                'No se pudo publicar la reseña. Revisa los datos e inténtalo de nuevo.',
              )
            : null
        }
        onDismissServerError={clearError}
      />

      <ReviewsList
        loading={loading}
        error={error}
        items={data?.items ?? null}
        total={data?.total ?? 0}
        page={page}
        onPageChange={setPage}
        onRetry={refetch}
      />
    </section>
  )
}

interface ReviewsListProps {
  loading: boolean
  error: Error | null
  items: Review[] | null
  total: number
  page: number
  onPageChange: (page: number) => void
  onRetry: () => void
}

function ReviewsList({
  loading,
  error,
  items,
  total,
  page,
  onPageChange,
  onRetry,
}: ReviewsListProps) {
  if (loading && items === null) return <Loading label="Cargando reseñas…" />
  if (error) {
    return (
      <ErrorState
        message={errorMessage(error, 'No se pudieron cargar las reseñas.')}
        onRetry={onRetry}
      />
    )
  }
  if (items && items.length === 0) {
    return <EmptyState title="Todavía no hay reseñas" hint="Sé la primera persona en dejar una." />
  }
  if (!items) return null

  return (
    <>
      <ul className={styles.reviewList}>
        {items.map((review) => (
          <ReviewItem key={review.id} review={review} />
        ))}
      </ul>
      <Pagination
        page={page}
        pageSize={REVIEWS_PAGE_SIZE}
        total={total}
        onPageChange={onPageChange}
      />
    </>
  )
}
