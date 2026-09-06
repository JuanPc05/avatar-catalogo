import { describe, expect, it } from 'vitest'
import { affiliationToken } from './affiliationToken'

describe('affiliationToken', () => {
  it('mapea cada nación a su token', () => {
    expect(affiliationToken('Southern Water Tribe')).toBe('var(--nation-water)')
    expect(affiliationToken('Earth Kingdom')).toBe('var(--nation-earth)')
    expect(affiliationToken('Fire Nation')).toBe('var(--nation-fire)')
    expect(affiliationToken('Southern Air Temple')).toBe('var(--nation-air)')
  })

  it('reconoce la nación como substring y sin distinguir mayúsculas', () => {
    expect(affiliationToken('air nomad')).toBe('var(--nation-air)')
    expect(affiliationToken('WATER')).toBe('var(--nation-water)')
  })

  it('cae al acento ámbar si la afiliación es desconocida, vacía o ausente', () => {
    expect(affiliationToken('Spirit World')).toBe('var(--color-accent)')
    expect(affiliationToken('')).toBe('var(--color-accent)')
    expect(affiliationToken(undefined)).toBe('var(--color-accent)')
    expect(affiliationToken(null)).toBe('var(--color-accent)')
  })
})
