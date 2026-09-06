import { request } from './client'
import type {
  CharacterDetail,
  CharacterListItem,
  ListCharactersParams,
  NewReview,
  Paged,
  Review,
} from './types'

export function listCharacters(
  params: ListCharactersParams = {},
): Promise<Paged<CharacterListItem>> {
  return request('/characters', { query: { ...params } })
}

export function getCharacter(id: string): Promise<CharacterDetail> {
  return request(`/characters/${encodeURIComponent(id)}`)
}

export function listReviews(
  id: string,
  page = 1,
  pageSize = 5,
): Promise<Paged<Review>> {
  return request(`/characters/${encodeURIComponent(id)}/reviews`, {
    query: { page, page_size: pageSize },
  })
}

export function addReview(id: string, payload: NewReview): Promise<{ id: string }> {
  return request(`/characters/${encodeURIComponent(id)}/reviews`, {
    method: 'POST',
    body: payload,
  })
}
