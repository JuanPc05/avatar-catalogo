"""Cableado por inyección de dependencias (Depends).

Aquí se compone todo: sesión por request (Unit of Work), repositorios, read
adapter y casos de uso. El resto del código recibe estas piezas ya construidas
y tipadas contra los `Protocol`; nunca ve la clase concreta.
"""

from collections.abc import Iterator
from functools import lru_cache
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.adapters.outbound.catalog_read_adapter import SqlAlchemyCatalogReadAdapter
from app.adapters.outbound.character_repository import SqlAlchemyCharacterRepository
from app.adapters.outbound.database import get_session_factory
from app.adapters.outbound.review_repository import SqlAlchemyReviewRepository
from app.adapters.outbound.sample_api_avatar_adapter import SampleApiAvatarAdapter
from app.config import get_settings
from app.application.ports import (
    CatalogReadPort,
    CatalogSourcePort,
    CharacterRepositoryPort,
    ReviewRepositoryPort,
)
from app.application.use_cases.add_review import AddReview
from app.application.use_cases.delete_review import DeleteReview
from app.application.use_cases.generators import Clock, IdGenerator, new_uuid, utc_now
from app.application.use_cases.import_character import ImportCharacter
from app.application.use_cases.search_external_catalog import SearchExternalCatalog


# ─────────────────────────── Unit of Work por request ───────────────────────


def get_session() -> Iterator[Session]:
    """Abre una `Session` por request y controla la transacción AQUÍ:

    - si la request termina bien -> commit
    - si algo lanza (incluida una excepción de dominio) -> rollback
    - siempre -> close

    Los repositorios solo hacen `flush`; el commit/rollback es de esta capa.
    """
    session = get_session_factory()()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


SessionDep = Annotated[Session, Depends(get_session)]


# ─────────────────────── Repositorios y read adapter ────────────────────────
# El tipo de retorno es el Protocol: quien los reciba no conoce la clase concreta.


def get_character_repository(session: SessionDep) -> CharacterRepositoryPort:
    return SqlAlchemyCharacterRepository(session)


def get_review_repository(session: SessionDep) -> ReviewRepositoryPort:
    return SqlAlchemyReviewRepository(session)


def get_catalog_read(session: SessionDep) -> CatalogReadPort:
    return SqlAlchemyCatalogReadAdapter(session)


@lru_cache(maxsize=1)
def _catalog_source_singleton() -> SampleApiAvatarAdapter:
    # Único por proceso (reutiliza el pool de conexiones de httpx), igual que el
    # engine de la base. Se construye de forma perezosa en la primera request.
    return SampleApiAvatarAdapter(base_url=get_settings().avatar_api_base)


def get_catalog_source() -> CatalogSourcePort:
    return _catalog_source_singleton()


CharacterRepositoryDep = Annotated[
    CharacterRepositoryPort, Depends(get_character_repository)
]
ReviewRepositoryDep = Annotated[ReviewRepositoryPort, Depends(get_review_repository)]
CatalogReadDep = Annotated[CatalogReadPort, Depends(get_catalog_read)]
CatalogSourceDep = Annotated[CatalogSourcePort, Depends(get_catalog_source)]


# ─────────────────────────── Generadores reales ─────────────────────────────


def get_clock() -> Clock:
    return utc_now


def get_id_generator() -> IdGenerator:
    return new_uuid


ClockDep = Annotated[Clock, Depends(get_clock)]
IdGeneratorDep = Annotated[IdGenerator, Depends(get_id_generator)]


# ──────────────────────────────── Casos de uso ──────────────────────────────


def get_add_review(
    characters: CharacterRepositoryDep,
    reviews: ReviewRepositoryDep,
    clock: ClockDep,
    id_generator: IdGeneratorDep,
) -> AddReview:
    return AddReview(
        characters=characters,
        reviews=reviews,
        clock=clock,
        id_generator=id_generator,
    )


def get_delete_review(reviews: ReviewRepositoryDep) -> DeleteReview:
    return DeleteReview(reviews=reviews)


def get_import_character(
    source: CatalogSourceDep,
    characters: CharacterRepositoryDep,
    id_generator: IdGeneratorDep,
) -> ImportCharacter:
    return ImportCharacter(
        source=source, characters=characters, id_generator=id_generator
    )


def get_search_external_catalog(source: CatalogSourceDep) -> SearchExternalCatalog:
    return SearchExternalCatalog(source=source)


AddReviewDep = Annotated[AddReview, Depends(get_add_review)]
DeleteReviewDep = Annotated[DeleteReview, Depends(get_delete_review)]
ImportCharacterDep = Annotated[ImportCharacter, Depends(get_import_character)]
SearchExternalCatalogDep = Annotated[
    SearchExternalCatalog, Depends(get_search_external_catalog)
]
