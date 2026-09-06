import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import { RatingStars } from './RatingStars'

describe('RatingStars', () => {
  it('modo interactivo: renderiza 5 estrellas y reporta el valor elegido', async () => {
    const onChange = vi.fn()
    render(<RatingStars interactive value={0} onChange={onChange} />)

    const stars = screen.getAllByRole('radio')
    expect(stars).toHaveLength(5)

    await userEvent.click(stars[3])
    expect(onChange).toHaveBeenCalledWith(4)
  })

  it('modo lectura: no hay controles y expone el promedio como etiqueta', () => {
    render(<RatingStars value={3.5} />)

    expect(screen.queryAllByRole('radio')).toHaveLength(0)
    expect(screen.getByRole('img')).toHaveAttribute(
      'aria-label',
      expect.stringContaining('3.5'),
    )
  })

  it('modo lectura sin valoraciones: lo indica en la etiqueta', () => {
    render(<RatingStars value={null} />)
    expect(screen.getByRole('img')).toHaveAttribute('aria-label', 'Sin valoraciones')
  })
})
