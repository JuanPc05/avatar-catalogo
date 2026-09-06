import type { Review } from '../api/types'
import { formatDate } from '../lib/formatDate'
import { RatingStars } from './RatingStars'
import styles from './ReviewItem.module.css'

export function ReviewItem({ review }: { review: Review }) {
  return (
    <li className={styles.item}>
      <div className={styles.head}>
        <span className={styles.alias}>{review.author_alias}</span>
        <RatingStars value={review.rating} size="sm" />
        <time className={styles.date} dateTime={review.created_at}>
          {formatDate(review.created_at)}
        </time>
      </div>
      <p className={styles.body}>{review.body}</p>
    </li>
  )
}
