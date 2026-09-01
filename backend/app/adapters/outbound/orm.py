"""Modelos declarativos de SQLAlchemy (esquema de la base).

IMPORTANTE: estos modelos NO son las entidades de dominio. Son la
representación de las tablas. La traducción entre ambos mundos vive en
`mappers.py`; el dominio jamás importa este módulo.

No hay columnas `avg_rating` ni `review_count`: son valores derivados que
calcula el read adapter en tiempo de consulta.
"""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, SmallInteger, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Base declarativa común. `Base.metadata` agrupa todas las tablas."""


def _utcnow_naive() -> datetime:
    # MariaDB (DATETIME) no almacena zona horaria. Fijamos la convención de que
    # todo lo persistido está en UTC y se guarda como naive.
    return datetime.now(timezone.utc).replace(tzinfo=None)


class CharacterModel(Base):
    __tablename__ = "characters"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    # Identidad canónica en la fuente externa. UNIQUE: respaldo en la base a la
    # deduplicación que hará la capa de aplicación al importar.
    external_id: Mapped[str] = mapped_column(String(128), nullable=False, unique=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    image_url: Mapped[str] = mapped_column(String(1024), nullable=False)
    affiliation: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    # El dominio `Character` no tiene `created_at`: esta columna existe solo para
    # poder ordenar el catálogo por antigüedad (SortField.CREATED_AT). La
    # rellena este default en el INSERT; los mappers no la tocan.
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=_utcnow_naive
    )


class ReviewModel(Base):
    __tablename__ = "reviews"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    character_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("characters.id"), nullable=False
    )
    # `author_alias` y `rating` se guardan como datos planos; los value objects
    # `AuthorAlias` / `Rating` se reconstruyen al mapear a dominio.
    author_alias: Mapped[str] = mapped_column(String(40), nullable=False)
    rating: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    # A diferencia de Character, el dominio `Review` SÍ tiene `created_at`: aquí
    # lo aporta el mapper. El default cubre solo el caso de que no llegue.
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=_utcnow_naive
    )
