"""Capa de aplicación: casos de uso y contratos (puertos + DTOs).

Depende solo del dominio y de los puertos. No importa fastapi, sqlalchemy,
httpx ni pydantic. En esta fase contiene únicamente contratos y estructuras
de datos; los casos de uso se añaden más adelante.
"""

from app.application.dto import (
    CharacterDetail,
    CharacterFilter,
    CharacterListItem,
    ExternalCharacterDetail,
    ExternalCharacterSummary,
    Pagination,
    PagedResult,
    ReviewView,
    SortDirection,
    SortField,
    SortSpec,
)
from app.application.ports import (
    CatalogReadPort,
    CatalogSourcePort,
    CharacterRepositoryPort,
    ReviewRepositoryPort,
)

__all__ = [
    "CatalogReadPort",
    "CatalogSourcePort",
    "CharacterDetail",
    "CharacterFilter",
    "CharacterListItem",
    "CharacterRepositoryPort",
    "ExternalCharacterDetail",
    "ExternalCharacterSummary",
    "Pagination",
    "PagedResult",
    "ReviewRepositoryPort",
    "ReviewView",
    "SortDirection",
    "SortField",
    "SortSpec",
]
