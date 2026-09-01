"""Capa de dominio: PURA.

No importa FastAPI, SQLAlchemy, httpx ni Pydantic. Solo Python estándar y
type hints. La dependencia apunta hacia adentro: nada de aquí conoce las capas
externas.
"""

from app.domain.entities import Character, Review
from app.domain.exceptions import (
    CharacterAlreadyImported,
    CharacterNotFound,
    DomainError,
    ExternalCharacterNotFound,
    InvalidAuthorAlias,
    InvalidRating,
    InvalidReviewBody,
    ReviewNotFound,
)
from app.domain.value_objects import AuthorAlias, Rating

__all__ = [
    "AuthorAlias",
    "Character",
    "CharacterAlreadyImported",
    "CharacterNotFound",
    "DomainError",
    "ExternalCharacterNotFound",
    "InvalidAuthorAlias",
    "InvalidRating",
    "InvalidReviewBody",
    "Rating",
    "Review",
    "ReviewNotFound",
]
