"""Modelos Pydantic del borde HTTP (request / response).

Viven SOLO aquí. No se mezclan con las entidades de dominio ni con los DTOs de
`app/application`: las respuestas se construyen a partir de esos DTOs con
`model_validate` (los nombres de campo coinciden), de modo que nada del interior
se filtra a la API sin pasar por un modelo de respuesta.
"""

from datetime import datetime
from typing import Any, Generic, TypeVar

from pydantic import BaseModel, ConfigDict

from app.application.dto import PagedResult


class _FromDTO(BaseModel):
    """Base de los modelos de respuesta: se construyen desde un DTO (dataclass)
    leyendo sus atributos."""

    model_config = ConfigDict(from_attributes=True)


# ─────────────────────────────── Error uniforme ─────────────────────────────


class ErrorResponse(BaseModel):
    """Cuerpo uniforme de TODAS las respuestas de error: `{ "detail": "..." }`."""

    detail: str


# ─────────────────────────────── Requests ───────────────────────────────────
# Validación de FORMA: tipos + una cota máxima laxa para strings. La validación
# de negocio (rango de rating, alias no vacío y <= 40, body <= 2000...) la hacen
# los value objects dentro del caso de uso; no se duplica aquí.


class AddReviewRequest(BaseModel):
    model_config = ConfigDict(str_max_length=10_000)

    author_alias: str
    rating: int
    body: str


class ImportCharacterRequest(BaseModel):
    model_config = ConfigDict(str_max_length=10_000)

    external_id: str


# ─────────────────────────── Responses de lectura ───────────────────────────


class CharacterListItemResponse(_FromDTO):
    id: str
    name: str
    image_url: str
    affiliation: str
    avg_rating: float | None
    review_count: int


class CharacterDetailResponse(_FromDTO):
    id: str
    name: str
    image_url: str
    affiliation: str
    description: str
    avg_rating: float | None
    review_count: int


class ReviewResponse(_FromDTO):
    id: str
    author_alias: str
    rating: int
    body: str
    created_at: datetime


class ExternalCharacterSummaryResponse(_FromDTO):
    external_id: str
    name: str
    image_url: str | None


# ─────────────────────────── Responses de escritura ─────────────────────────


class ReviewCreatedResponse(BaseModel):
    id: str


class CharacterImportedResponse(BaseModel):
    id: str


# ─────────────────────────── Página genérica ────────────────────────────────

ItemT = TypeVar("ItemT")


class PagedResponse(BaseModel, Generic[ItemT]):
    items: list[ItemT]
    total: int
    page: int
    page_size: int


def to_paged(
    result: "PagedResult[Any]", response_type: type[BaseModel]
) -> "PagedResponse[Any]":
    """Convierte un `PagedResult` de application en su `PagedResponse` HTTP,
    mapeando cada item con el modelo de respuesta indicado."""
    return PagedResponse[Any](
        items=[response_type.model_validate(item) for item in result.items],
        total=result.total,
        page=result.page,
        page_size=result.page_size,
    )
