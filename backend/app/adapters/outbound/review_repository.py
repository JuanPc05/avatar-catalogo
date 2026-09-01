"""Adaptador de persistencia para `ReviewRepositoryPort` (lado de comando)."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.adapters.outbound.mappers import review_to_domain, review_to_model
from app.adapters.outbound.orm import ReviewModel
from app.domain.entities import Review


class SqlAlchemyReviewRepository:
    """Implementa `ReviewRepositoryPort` sobre SQLAlchemy.

    Igual que el repo de personajes: `Session` inyectada, `add` hace `flush`
    (no `commit`), y devuelve entidades de dominio vía los mappers.
    """

    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, review: Review) -> None:
        self._session.add(review_to_model(review))
        self._session.flush()

    def get_by_id(self, review_id: str) -> Review | None:
        model = self._session.get(ReviewModel, review_id)
        return review_to_domain(model) if model is not None else None

    def delete(self, review_id: str) -> None:
        model = self._session.get(ReviewModel, review_id)
        # Borrar algo que no existe es un no-op: el contrato del puerto no pide
        # señalarlo (mismo comportamiento que el fake en memoria del paso 2).
        if model is not None:
            self._session.delete(model)
            self._session.flush()
