"""Rutas públicas (invitado, sin autenticación).

Cada endpoint: parsea la petición -> llama al caso de uso o al read port ->
traduce el resultado a un modelo de respuesta. Sin lógica de negocio.
"""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query, status

from app.adapters.inbound.dependencies import AddReviewDep, CatalogReadDep
from app.adapters.inbound.schemas import (
    AddReviewRequest,
    CharacterDetailResponse,
    CharacterListItemResponse,
    PagedResponse,
    ReviewCreatedResponse,
    ReviewResponse,
    to_paged,
)
from app.application.dto import (
    CharacterFilter,
    Pagination,
    SortDirection,
    SortField,
    SortSpec,
)

router = APIRouter(prefix="/characters", tags=["characters"])

_PageParam = Annotated[int, Query(ge=1)]
_PageSizeParam = Annotated[int, Query(ge=1, le=100)]


@router.get("", response_model=PagedResponse[CharacterListItemResponse])
def list_characters(
    catalog: CatalogReadDep,
    name: Annotated[str | None, Query()] = None,
    affiliation: Annotated[str | None, Query()] = None,
    page: _PageParam = 1,
    page_size: _PageSizeParam = 20,
    sort_field: Annotated[SortField, Query()] = SortField.NAME,
    sort_direction: Annotated[SortDirection, Query()] = SortDirection.ASC,
) -> PagedResponse[CharacterListItemResponse]:
    result = catalog.list_characters(
        CharacterFilter(name=name, affiliation=affiliation),
        Pagination(page=page, page_size=page_size),
        SortSpec(field=sort_field, direction=sort_direction),
    )
    return to_paged(result, CharacterListItemResponse)


@router.get("/{character_id}", response_model=CharacterDetailResponse)
def get_character_detail(
    catalog: CatalogReadDep,
    character_id: Annotated[str, Path()],
) -> CharacterDetailResponse:
    detail = catalog.get_character_detail(character_id)
    if detail is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Personaje no encontrado"
        )
    return CharacterDetailResponse.model_validate(detail)


@router.get(
    "/{character_id}/reviews", response_model=PagedResponse[ReviewResponse]
)
def list_reviews(
    catalog: CatalogReadDep,
    character_id: Annotated[str, Path()],
    page: _PageParam = 1,
    page_size: _PageSizeParam = 20,
) -> PagedResponse[ReviewResponse]:
    result = catalog.list_reviews(
        character_id, Pagination(page=page, page_size=page_size)
    )
    return to_paged(result, ReviewResponse)


@router.post(
    "/{character_id}/reviews",
    status_code=status.HTTP_201_CREATED,
    response_model=ReviewCreatedResponse,
)
def add_review(
    add_review_use_case: AddReviewDep,
    character_id: Annotated[str, Path()],
    payload: AddReviewRequest,
) -> ReviewCreatedResponse:
    review_id = add_review_use_case.execute(
        character_id=character_id,
        author_alias=payload.author_alias,
        rating=payload.rating,
        body=payload.body,
    )
    return ReviewCreatedResponse(id=review_id)
