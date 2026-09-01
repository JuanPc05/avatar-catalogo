"""Traducción ORM <-> entidades de dominio.

Funciones puras: reciben un objeto y devuelven otro, sin I/O ni estado. Son el
único punto donde se cruza la frontera entre el modelo de persistencia y el
modelo de dominio. El dominio nunca importa SQLAlchemy; estas funciones sí.
"""

from __future__ import annotations

from datetime import datetime, timezone

from app.adapters.outbound.orm import CharacterModel, ReviewModel
from app.domain.entities import Character, Review
from app.domain.value_objects import AuthorAlias, Rating


def _to_naive_utc(value: datetime) -> datetime:
    """Normaliza a UTC naive, la convención de almacenamiento. Un datetime ya
    naive se asume en UTC y se deja igual."""
    if value.tzinfo is not None:
        return value.astimezone(timezone.utc).replace(tzinfo=None)
    return value


# ─────────────────────────────── Character ──────────────────────────────────


def character_to_domain(model: CharacterModel) -> Character:
    return Character(
        id=model.id,
        external_id=model.external_id,
        name=model.name,
        image_url=model.image_url,
        affiliation=model.affiliation,
        description=model.description,
    )


def character_to_model(entity: Character) -> CharacterModel:
    return CharacterModel(
        id=entity.id,
        external_id=entity.external_id,
        name=entity.name,
        image_url=entity.image_url,
        affiliation=entity.affiliation,
        description=entity.description,
        # created_at: lo pone el default de la columna. El dominio no lo maneja.
    )


# ──────────────────────────────── Review ────────────────────────────────────


def review_to_domain(model: ReviewModel) -> Review:
    # El lado de comando SÍ reconstruye los value objects (se autovalidan; el
    # dato de la base ya era válido cuando se escribió).
    return Review(
        id=model.id,
        character_id=model.character_id,
        author_alias=AuthorAlias(model.author_alias),
        rating=Rating(model.rating),
        body=model.body,
        created_at=model.created_at,
    )


def review_to_model(entity: Review) -> ReviewModel:
    return ReviewModel(
        id=entity.id,
        character_id=entity.character_id,
        author_alias=entity.author_alias.value,
        rating=entity.rating.value,
        body=entity.body,
        created_at=_to_naive_utc(entity.created_at),
    )
