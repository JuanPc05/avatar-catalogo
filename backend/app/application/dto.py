"""DTOs de la capa de aplicación.

Todos son `@dataclass(frozen=True)`: portadores de datos inmutables, sin lógica.
No son entidades de dominio ni modelos de Pydantic/SQLAlchemy: son estructuras
planas que cruzan la frontera entre capas (parámetros de consulta, view models
de lectura y los DTOs neutrales de la fuente externa).

Solo librería estándar: `dataclasses`, `datetime`, `enum`, `typing`.
"""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Generic, TypeVar

# ─────────────────────────── Parámetros de consulta ───────────────────────────


@dataclass(frozen=True)
class Pagination:
    """Página solicitada. Datos planos: la validación de rango (page >= 1, etc.)
    vive en el borde HTTP más adelante, no aquí."""

    page: int
    page_size: int


class SortDirection(Enum):
    """Sentido de ordenación. Los valores string sirven para mapear con los
    parámetros de la query HTTP más adelante."""

    ASC = "asc"
    DESC = "desc"


class SortField(Enum):
    """Campo por el que se ordena un listado de personajes."""

    NAME = "name"
    AVG_RATING = "avg_rating"
    CREATED_AT = "created_at"


@dataclass(frozen=True)
class SortSpec:
    field: SortField
    direction: SortDirection


@dataclass(frozen=True)
class CharacterFilter:
    """Filtros opcionales para el listado de personajes."""

    name: str | None = None
    affiliation: str | None = None


# ─────────────────────────── Resultado paginado genérico ──────────────────────

T = TypeVar("T")


@dataclass(frozen=True)
class PagedResult(Generic[T]):
    """Una página de resultados de tipo `T` más los metadatos de paginación.
    `Generic[T]` es el equivalente al `<T>` de Java."""

    items: list[T]
    total: int
    page: int
    page_size: int


# ─────────────────────── DTOs de lectura (view models) ────────────────────────
# NO son entidades: el lado de lectura (CQRS) no reconstruye agregados ni value
# objects. `avg_rating` y `review_count` se calculan en el read adapter.


@dataclass(frozen=True)
class CharacterListItem:
    id: str
    name: str
    image_url: str
    affiliation: str
    avg_rating: float | None
    review_count: int


@dataclass(frozen=True)
class CharacterDetail:
    id: str
    name: str
    image_url: str
    affiliation: str
    description: str
    avg_rating: float | None
    review_count: int


@dataclass(frozen=True)
class ReviewView:
    """Reseña tal como se muestra. OJO: `author_alias` y `rating` son str/int
    planos, NO los value objects `AuthorAlias` / `Rating`."""

    id: str
    author_alias: str
    rating: int
    body: str
    created_at: datetime


# ────────────── DTOs neutrales de la fuente externa (anticorrupción) ──────────
# `CatalogSourcePort` devuelve ESTO, nunca el JSON crudo de la API externa.


@dataclass(frozen=True)
class ExternalCharacterSummary:
    external_id: str
    name: str
    image_url: str | None


@dataclass(frozen=True)
class ExternalCharacterDetail:
    external_id: str
    name: str
    image_url: str
    affiliation: str
    description: str
