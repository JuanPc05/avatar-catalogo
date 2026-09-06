import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { describe, expect, it } from 'vitest'
import type { CharacterListItem } from '../api/types'
import { CharacterCard } from './CharacterCard'

const character: CharacterListItem = {
  id: 'c1',
  name: 'Aang',
  image_url: 'https://example.test/aang.png',
  affiliation: 'Southern Air Temple',
  avg_rating: 4,
  review_count: 7,
}

function renderCard(overrides: Partial<CharacterListItem> = {}) {
  return render(
    <MemoryRouter>
      <CharacterCard character={{ ...character, ...overrides }} />
    </MemoryRouter>,
  )
}

describe('CharacterCard', () => {
  it('muestra nombre y valoración', () => {
    renderCard()
    expect(screen.getByText('Aang')).toBeInTheDocument()
    expect(screen.getByText('4.0')).toBeInTheDocument()
    expect(screen.getByText('(7)')).toBeInTheDocument()
  })

  it('enlaza al detalle del personaje', () => {
    renderCard()
    expect(screen.getByRole('link')).toHaveAttribute('href', '/characters/c1')
  })

  it('sin reseñas: lo indica en vez de un número', () => {
    renderCard({ avg_rating: null, review_count: 0 })
    expect(screen.getByText('Sin reseñas')).toBeInTheDocument()
  })
})
