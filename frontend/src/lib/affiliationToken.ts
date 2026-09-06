/**
 * Token CSS de acento para una afiliación.
 *
 * Busca "water" / "earth" / "fire" / "air" como substring, sin distinguir
 * mayúsculas ("Southern Air Temple" -> aire). Si no reconoce la nación, o la
 * afiliación está vacía o ausente, cae al acento por defecto (ámbar).
 */

export type NationToken =
  | 'var(--nation-water)'
  | 'var(--nation-earth)'
  | 'var(--nation-fire)'
  | 'var(--nation-air)'
  | 'var(--color-accent)'

const MATCHERS: ReadonlyArray<readonly [RegExp, NationToken]> = [
  [/water/i, 'var(--nation-water)'],
  [/earth/i, 'var(--nation-earth)'],
  [/fire/i, 'var(--nation-fire)'],
  [/air/i, 'var(--nation-air)'],
]

export const FALLBACK_TOKEN: NationToken = 'var(--color-accent)'

export function affiliationToken(affiliation?: string | null): NationToken {
  if (!affiliation) return FALLBACK_TOKEN
  for (const [pattern, token] of MATCHERS) {
    if (pattern.test(affiliation)) return token
  }
  return FALLBACK_TOKEN
}
