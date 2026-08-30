"""Capa de dominio: PURA.

No importa FastAPI, SQLAlchemy, httpx ni Pydantic. Solo Python estándar y
type hints. La dependencia apunta hacia adentro: nada de aquí conoce las capas
externas.
"""

from app.domain.entities import Character, Review
from app.domain.exceptions import (
    DomainError,
    InvalidAuthorAlias,
    InvalidRating,
    InvalidReviewBody,
)
from app.domain.value_objects import AuthorAlias, Rating

__all__ = [
    "AuthorAlias",
    "Character",
    "DomainError",
    "InvalidAuthorAlias",
    "InvalidRating",
    "InvalidReviewBody",
    "Rating",
    "Review",
]
