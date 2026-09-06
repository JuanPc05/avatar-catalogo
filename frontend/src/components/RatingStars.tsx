import { useState } from 'react'
import styles from './RatingStars.module.css'

const STARS = [1, 2, 3, 4, 5] as const
const STAR = '★'

type Size = 'sm' | 'md' | 'lg'

interface BaseProps {
  size?: Size
}

interface ReadProps extends BaseProps {
  /** Promedio 0..5 (puede ser fraccional). `null` = sin valoraciones. */
  value: number | null
  interactive?: false
  onChange?: never
}

interface InteractiveProps extends BaseProps {
  /** Valoración elegida, 0 = ninguna todavía. */
  value: number
  interactive: true
  onChange: (value: number) => void
}

type RatingStarsProps = ReadProps | InteractiveProps

/**
 * Un solo componente, dos modos:
 *  - lectura (por defecto): muestra el promedio, con relleno fraccional.
 *  - interactivo (`interactive`): 5 botones; `onChange` recibe 1..5.
 */
export function RatingStars(props: RatingStarsProps) {
  const size = props.size ?? 'md'

  if (props.interactive) {
    return <InteractiveStars value={props.value} onChange={props.onChange} size={size} />
  }
  return <ReadOnlyStars value={props.value} size={size} />
}

function ReadOnlyStars({ value, size }: { value: number | null; size: Size }) {
  const rating = Math.max(0, Math.min(5, value ?? 0))
  const label =
    value == null ? 'Sin valoraciones' : `${rating.toFixed(1)} de 5`

  return (
    <span
      className={`${styles.stars} ${styles[size]}`}
      role="img"
      aria-label={label}
    >
      {STARS.map((n) => {
        const fill = Math.max(0, Math.min(1, rating - (n - 1)))
        return (
          <span key={n} className={styles.star} aria-hidden="true">
            <span className={styles.empty}>{STAR}</span>
            <span className={styles.fill} style={{ width: `${fill * 100}%` }}>
              {STAR}
            </span>
          </span>
        )
      })}
    </span>
  )
}

function InteractiveStars({
  value,
  onChange,
  size,
}: {
  value: number
  onChange: (value: number) => void
  size: Size
}) {
  const [hover, setHover] = useState<number | null>(null)
  const shown = hover ?? value

  return (
    <span
      className={`${styles.stars} ${styles[size]} ${styles.interactive}`}
      role="radiogroup"
      aria-label="Elige una valoración"
    >
      {STARS.map((n) => (
        <button
          key={n}
          type="button"
          className={styles.starButton}
          role="radio"
          aria-checked={value === n}
          aria-label={`${n} ${n === 1 ? 'estrella' : 'estrellas'}`}
          data-filled={shown >= n}
          onClick={() => onChange(n)}
          onMouseEnter={() => setHover(n)}
          onMouseLeave={() => setHover(null)}
          onFocus={() => setHover(n)}
          onBlur={() => setHover(null)}
        >
          {STAR}
        </button>
      ))}
    </span>
  )
}
