"""Adaptador de LECTURA para `CatalogReadPort` (lado de consulta / CQRS).

Construye DTOs directamente a partir de SQL optimizado. NO reconstruye
entidades ni value objects y NO usa los mappers del lado de comando.
`avg_rating` y `review_count` se calculan en la propia consulta (query-time):
un personaje sin reseñas devuelve `avg_rating = None` y `review_count = 0`.
"""

from __future__ import annotations

from typing import Any

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.adapters.outbound.orm import CharacterModel, ReviewModel
from app.application.dto import (
    CharacterDetail,
    CharacterFilter,
    CharacterListItem,
    PagedResult,
    Pagination,
    ReviewView,
    SortDirection,
    SortField,
    SortSpec,
)


class SqlAlchemyCatalogReadAdapter:
    def __init__(self, session: Session) -> None:
        self._session = session

    # ── Personajes ──────────────────────────────────────────────────────────

    def list_characters(
        self,
        filter: CharacterFilter,
        page: Pagination,
        sort: SortSpec,
    ) -> PagedResult[CharacterListItem]:
        avg_rating = func.avg(ReviewModel.rating)
        review_count = func.count(ReviewModel.id)

        rows_stmt = (
            select(
                CharacterModel.id,
                CharacterModel.name,
                CharacterModel.image_url,
                CharacterModel.affiliation,
                avg_rating.label("avg_rating"),
                review_count.label("review_count"),
            )
            .outerjoin(ReviewModel, ReviewModel.character_id == CharacterModel.id)
            # Agrupamos por la PK; MariaDB reconoce la dependencia funcional del
            # resto de columnas de `characters` sobre ella.
            .group_by(CharacterModel.id)
        )
        rows_stmt = self._apply_character_filter(rows_stmt, filter)
        rows_stmt = self._apply_character_sort(rows_stmt, sort, avg_rating)

        offset = max(page.page - 1, 0) * page.page_size
        rows_stmt = rows_stmt.limit(page.page_size).offset(offset)
        rows = self._session.execute(rows_stmt).all()

        # `total` = nº de personajes que cumplen el filtro (no filas tras el
        # JOIN). Se cuenta sin unir a reviews para no multiplicar.
        total_stmt = self._apply_character_filter(
            select(func.count()).select_from(CharacterModel), filter
        )
        total = int(self._session.execute(total_stmt).scalar_one())

        items = [
            CharacterListItem(
                id=row.id,
                name=row.name,
                image_url=row.image_url,
                affiliation=row.affiliation,
                avg_rating=_as_float_or_none(row.avg_rating),
                review_count=int(row.review_count),
            )
            for row in rows
        ]
        return PagedResult(
            items=items, total=total, page=page.page, page_size=page.page_size
        )

    def get_character_detail(self, character_id: str) -> CharacterDetail | None:
        avg_rating = func.avg(ReviewModel.rating)
        review_count = func.count(ReviewModel.id)

        stmt = (
            select(
                CharacterModel.id,
                CharacterModel.name,
                CharacterModel.image_url,
                CharacterModel.affiliation,
                CharacterModel.description,
                avg_rating.label("avg_rating"),
                review_count.label("review_count"),
            )
            .outerjoin(ReviewModel, ReviewModel.character_id == CharacterModel.id)
            .where(CharacterModel.id == character_id)
            .group_by(CharacterModel.id)
        )
        row = self._session.execute(stmt).first()
        if row is None:
            return None
        return CharacterDetail(
            id=row.id,
            name=row.name,
            image_url=row.image_url,
            affiliation=row.affiliation,
            description=row.description,
            avg_rating=_as_float_or_none(row.avg_rating),
            review_count=int(row.review_count),
        )

    # ── Reseñas ─────────────────────────────────────────────────────────────

    def list_reviews(
        self, character_id: str, page: Pagination
    ) -> PagedResult[ReviewView]:
        offset = max(page.page - 1, 0) * page.page_size
        rows_stmt = (
            select(ReviewModel)
            .where(ReviewModel.character_id == character_id)
            # Más recientes primero; `id` como desempate para un orden estable.
            .order_by(ReviewModel.created_at.desc(), ReviewModel.id.asc())
            .limit(page.page_size)
            .offset(offset)
        )
        models = self._session.execute(rows_stmt).scalars().all()

        total = int(
            self._session.execute(
                select(func.count())
                .select_from(ReviewModel)
                .where(ReviewModel.character_id == character_id)
            ).scalar_one()
        )

        items = [
            ReviewView(
                id=m.id,
                author_alias=m.author_alias,
                rating=m.rating,
                body=m.body,
                created_at=m.created_at,
            )
            for m in models
        ]
        return PagedResult(
            items=items, total=total, page=page.page, page_size=page.page_size
        )

    # ── Helpers ─────────────────────────────────────────────────────────────

    @staticmethod
    def _apply_character_filter(
        stmt: Select[Any], filter: CharacterFilter
    ) -> Select[Any]:
        if filter.name is not None:
            stmt = stmt.where(CharacterModel.name.like(f"%{filter.name}%"))
        if filter.affiliation is not None:
            # Substring case-insensitive (igual que `name`): la afiliación real
            # viene de SampleAPIs ("Southern Air Temple", "Air Nomad", ...), así
            # que un filtro por nación ("Air") tiene que casar por contención,
            # no por igualdad exacta.
            stmt = stmt.where(CharacterModel.affiliation.ilike(f"%{filter.affiliation}%"))
        return stmt

    @staticmethod
    def _apply_character_sort(
        stmt: Select[Any], sort: SortSpec, avg_rating: Any
    ) -> Select[Any]:
        targets = {
            SortField.NAME: CharacterModel.name,
            SortField.AVG_RATING: avg_rating,
            SortField.CREATED_AT: CharacterModel.created_at,
        }
        target = targets[sort.field]
        ordered = target.asc() if sort.direction is SortDirection.ASC else target.desc()
        return stmt.order_by(ordered)


def _as_float_or_none(value: object) -> float | None:
    """MariaDB `AVG()` devuelve `Decimal`; el DTO expone `float | None`."""
    return None if value is None else float(value)  # type: ignore[arg-type]
