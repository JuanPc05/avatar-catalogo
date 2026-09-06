import type { CSSProperties } from 'react'
import { Link } from 'react-router-dom'
import type { CharacterListItem } from '../api/types'
import { affiliationToken } from '../lib/affiliationToken'
import { RatingStars } from './RatingStars'
import styles from './CharacterCard.module.css'

/** Tarjeta de personaje. El acento se colorea por nación (helper). */
export function CharacterCard({ character }: { character: CharacterListItem }) {
  const accent = affiliationToken(character.affiliation)

  return (
    <Link
      to={`/characters/${character.id}`}
      className={styles.card}
      style={{ '--card-accent': accent } as CSSProperties}
    >
      <div className={styles.media}>
        {character.image_url ? (
          <img
            src={character.image_url}
            alt=""
            loading="lazy"
            className={styles.image}
          />
        ) : (
          <div className={styles.imageFallback} aria-hidden="true" />
        )}
      </div>

      <div className={styles.body}>
        <h3 className={styles.name}>{character.name}</h3>
        {character.affiliation && (
          <p className={styles.affiliation}>{character.affiliation}</p>
        )}

        <div className={styles.rating}>
          <RatingStars value={character.avg_rating} size="sm" />
          <span className={styles.ratingValue}>
            {character.avg_rating != null
              ? character.avg_rating.toFixed(1)
              : 'Sin reseñas'}
          </span>
          {character.review_count > 0 && (
            <span className={styles.reviewCount}>({character.review_count})</span>
          )}
        </div>
      </div>
    </Link>
  )
}
