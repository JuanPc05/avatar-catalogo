"""Adaptador de persistencia para `CharacterRepositoryPort` (lado de comando)."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.adapters.outbound.mappers import character_to_domain, character_to_model
from app.adapters.outbound.orm import CharacterModel
from app.domain.entities import Character


class SqlAlchemyCharacterRepository:
    """Implementa `CharacterRepositoryPort` sobre SQLAlchemy.

    La `Session` se inyecta en el constructor: NO la crea ni la cierra el repo,
    y el commit/rollback es responsabilidad de una capa superior (la unidad de
    trabajo del caso de uso). `add` hace `flush`, no `commit`: así las
    restricciones de la base (p. ej. UNIQUE de `external_id`) fallan de
    inmediato, dentro de la transacción en curso.
    """

    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, character: Character) -> None:
        self._session.add(character_to_model(character))
        self._session.flush()

    def get_by_id(self, character_id: str) -> Character | None:
        model = self._session.get(CharacterModel, character_id)
        return character_to_domain(model) if model is not None else None

    def get_by_external_id(self, external_id: str) -> Character | None:
        model = self._session.execute(
            select(CharacterModel).where(CharacterModel.external_id == external_id)
        ).scalar_one_or_none()
        return character_to_domain(model) if model is not None else None
