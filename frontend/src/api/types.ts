/** Tipos que espejan los modelos de respuesta del backend (paso 5). */

export interface CharacterListItem {
  id: string
  name: string
  image_url: string
  affiliation: string
  avg_rating: number | null
  review_count: number
}

export interface CharacterDetail {
  id: string
  name: string
  image_url: string
  affiliation: string
  description: string
  avg_rating: number | null
  review_count: number
}

export interface Review {
  id: string
  author_alias: string
  rating: number
  body: string
  created_at: string // ISO 8601
}

export interface Paged<T> {
  items: T[]
  total: number
  page: number
  page_size: number
}

/** Solo los campos de orden que exponemos en la UI. */
export type SortField = 'name' | 'avg_rating'
export type SortDirection = 'asc' | 'desc'

export interface ListCharactersParams {
  name?: string
  affiliation?: string
  sort_field?: SortField
  sort_direction?: SortDirection
  page?: number
  page_size?: number
}

export interface NewReview {
  author_alias: string
  rating: number
  body: string
}
