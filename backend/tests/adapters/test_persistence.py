"""Tests de integración de la capa de persistencia contra MariaDB.

Ejercitan los repositorios (lado de comando) y el read adapter (lado de
consulta) contra una base real. Ver `conftest.py` para el arranque.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy.exc import IntegrityError

from app.adapters.outbound.catalog_read_adapter import SqlAlchemyCatalogReadAdapter
from app.adapters.outbound.character_repository import SqlAlchemyCharacterRepository
from app.adapters.outbound.review_repository import SqlAlchemyReviewRepository
from app.application.dto import (
    CharacterFilter,
    Pagination,
    SortDirection,
    SortField,
    SortSpec,
)
from app.application.ports import (
    CatalogReadPort,
    CharacterRepositoryPort,
    ReviewRepositoryPort,
)
from app.domain.entities import Character, Review
from app.domain.value_objects import AuthorAlias, Rating

_BASE_TIME = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)


# ─────────────────────────────── factories ──────────────────────────────────


def _character(
    *,
    id: str,
    external_id: str | None = None,
    name: str = "Aang",
    affiliation: str = "Air Nomads",
) -> Character:
    return Character(
        id=id,
        external_id=external_id if external_id is not None else f"ext-{id}",
        name=name,
        image_url=f"https://example.test/{id}.png",
        affiliation=affiliation,
        description=f"Descripción de {name}.",
    )


def _review(
    *,
    id: str,
    character_id: str,
    rating: int,
    alias: str = "AnonFan",
    body: str = "Reseña de prueba.",
    created_at: datetime | None = None,
) -> Review:
    return Review(
        id=id,
        character_id=character_id,
        author_alias=AuthorAlias(alias),
        rating=Rating(rating),
        body=body,
        created_at=created_at if created_at is not None else _BASE_TIME,
    )


# ─────────────────────────────── fixtures ───────────────────────────────────


@pytest.fixture
def characters(session) -> SqlAlchemyCharacterRepository:
    return SqlAlchemyCharacterRepository(session)


@pytest.fixture
def reviews(session) -> SqlAlchemyReviewRepository:
    return SqlAlchemyReviewRepository(session)


@pytest.fixture
def catalog(session) -> SqlAlchemyCatalogReadAdapter:
    return SqlAlchemyCatalogReadAdapter(session)


# ──────────────────────── contratos (paso 2) ────────────────────────────────


def test_adapters_satisfacen_los_puertos(characters, reviews, catalog) -> None:
    assert isinstance(characters, CharacterRepositoryPort)
    assert isinstance(reviews, ReviewRepositoryPort)
    assert isinstance(catalog, CatalogReadPort)


# ─────────────────────────── CharacterRepository ────────────────────────────


def test_guardar_y_recuperar_character(characters) -> None:
    aang = _character(id="c-aang", external_id="ext-aang")
    characters.add(aang)

    por_id = characters.get_by_id("c-aang")
    por_ext = characters.get_by_external_id("ext-aang")

    assert por_id == aang  # identidad por id
    assert por_id.name == "Aang"
    assert por_id.external_id == "ext-aang"
    assert por_ext == aang


def test_get_by_id_inexistente_devuelve_none(characters) -> None:
    assert characters.get_by_id("no-existe") is None


def test_external_id_es_unique(characters) -> None:
    characters.add(_character(id="c-1", external_id="dup"))

    with pytest.raises(IntegrityError):
        characters.add(_character(id="c-2", external_id="dup"))


# ─────────────────────────── ReviewRepository ───────────────────────────────


def test_guardar_y_recuperar_review(characters, reviews) -> None:
    characters.add(_character(id="c-aang"))
    review = _review(id="r-1", character_id="c-aang", rating=4, alias="Sokka")
    reviews.add(review)

    loaded = reviews.get_by_id("r-1")
    assert loaded == review
    assert isinstance(loaded.author_alias, AuthorAlias)
    assert isinstance(loaded.rating, Rating)
    assert loaded.author_alias.value == "Sokka"
    assert loaded.rating.value == 4


def test_delete_de_resena(characters, reviews, catalog) -> None:
    characters.add(_character(id="c-aang"))
    reviews.add(_review(id="r-1", character_id="c-aang", rating=5))
    reviews.add(_review(id="r-2", character_id="c-aang", rating=3))

    reviews.delete("r-1")

    assert reviews.get_by_id("r-1") is None
    detail = catalog.get_character_detail("c-aang")
    assert detail.review_count == 1
    assert detail.avg_rating == 3.0


def test_delete_inexistente_es_noop(reviews) -> None:
    reviews.delete("no-existe")  # no debe lanzar


# ─────────────────────── CatalogReadAdapter: agregados ──────────────────────


def test_list_characters_calcula_avg_y_count(characters, reviews, catalog) -> None:
    characters.add(_character(id="c-aang", name="Aang"))
    reviews.add(_review(id="r-1", character_id="c-aang", rating=5))
    reviews.add(_review(id="r-2", character_id="c-aang", rating=3))

    result = catalog.list_characters(
        CharacterFilter(),
        Pagination(page=1, page_size=10),
        SortSpec(field=SortField.NAME, direction=SortDirection.ASC),
    )

    assert result.total == 1
    (item,) = result.items
    assert item.id == "c-aang"
    assert item.avg_rating == 4.0
    assert item.review_count == 2


def test_personaje_sin_resenas_avg_none_count_cero(characters, catalog) -> None:
    characters.add(_character(id="c-toph", name="Toph"))

    listado = catalog.list_characters(
        CharacterFilter(),
        Pagination(page=1, page_size=10),
        SortSpec(field=SortField.NAME, direction=SortDirection.ASC),
    )
    (item,) = listado.items
    assert item.avg_rating is None
    assert item.review_count == 0

    detail = catalog.get_character_detail("c-toph")
    assert detail is not None
    assert detail.avg_rating is None
    assert detail.review_count == 0


def test_get_character_detail_inexistente_devuelve_none(catalog) -> None:
    assert catalog.get_character_detail("no-existe") is None


# ─────────────────── CatalogReadAdapter: filtro / orden / página ────────────


def _seed_cuatro(characters, reviews) -> None:
    # avg: katara 3.0, aang 4.0, zuko 5.0, toph sin reseñas
    characters.add(_character(id="c-aang", name="Aang", affiliation="Air Nomads"))
    characters.add(_character(id="c-katara", name="Katara", affiliation="Water Tribe"))
    characters.add(_character(id="c-zuko", name="Zuko", affiliation="Fire Nation"))
    characters.add(_character(id="c-toph", name="Toph", affiliation="Earth Kingdom"))
    reviews.add(_review(id="r-a1", character_id="c-aang", rating=5))
    reviews.add(_review(id="r-a2", character_id="c-aang", rating=3))
    reviews.add(_review(id="r-k1", character_id="c-katara", rating=2))
    reviews.add(_review(id="r-k2", character_id="c-katara", rating=4))
    reviews.add(_review(id="r-z1", character_id="c-zuko", rating=5))


def test_filtro_por_affiliation(characters, reviews, catalog) -> None:
    _seed_cuatro(characters, reviews)

    result = catalog.list_characters(
        CharacterFilter(affiliation="Fire Nation"),
        Pagination(page=1, page_size=10),
        SortSpec(field=SortField.NAME, direction=SortDirection.ASC),
    )

    assert result.total == 1
    assert [i.id for i in result.items] == ["c-zuko"]


def test_filtro_por_affiliation_es_substring_case_insensitive(
    characters, reviews, catalog
) -> None:
    characters.add(_character(id="c-1", name="Aang", affiliation="Southern Air Temple"))
    characters.add(_character(id="c-2", name="Tenzin", affiliation="Air Nomad"))
    characters.add(_character(id="c-3", name="Katara", affiliation="Southern Water Tribe"))

    result = catalog.list_characters(
        CharacterFilter(affiliation="air"),  # minúsculas, parcial
        Pagination(page=1, page_size=10),
        SortSpec(field=SortField.NAME, direction=SortDirection.ASC),
    )

    assert result.total == 2
    assert {i.id for i in result.items} == {"c-1", "c-2"}


def test_orden_por_avg_rating(characters, reviews, catalog) -> None:
    _seed_cuatro(characters, reviews)
    page = Pagination(page=1, page_size=10)

    asc = catalog.list_characters(
        CharacterFilter(),
        page,
        SortSpec(field=SortField.AVG_RATING, direction=SortDirection.ASC),
    )
    desc = catalog.list_characters(
        CharacterFilter(),
        page,
        SortSpec(field=SortField.AVG_RATING, direction=SortDirection.DESC),
    )

    # En MariaDB los NULL (toph, sin reseñas) van primero en ASC y últimos en DESC.
    assert [i.id for i in asc.items] == ["c-toph", "c-katara", "c-aang", "c-zuko"]
    assert [i.id for i in desc.items] == ["c-zuko", "c-aang", "c-katara", "c-toph"]


def test_paginacion_total_y_limite(characters, reviews, catalog) -> None:
    _seed_cuatro(characters, reviews)

    pag1 = catalog.list_characters(
        CharacterFilter(),
        Pagination(page=1, page_size=2),
        SortSpec(field=SortField.NAME, direction=SortDirection.ASC),
    )
    pag2 = catalog.list_characters(
        CharacterFilter(),
        Pagination(page=2, page_size=2),
        SortSpec(field=SortField.NAME, direction=SortDirection.ASC),
    )

    assert pag1.total == 4
    assert pag2.total == 4
    assert [i.id for i in pag1.items] == ["c-aang", "c-katara"]
    assert [i.id for i in pag2.items] == ["c-toph", "c-zuko"]


# ─────────────────── CatalogReadAdapter: list_reviews ──────────────────────


def test_list_reviews_paginado_y_ordenado(characters, reviews, catalog) -> None:
    characters.add(_character(id="c-aang"))
    reviews.add(
        _review(id="r-1", character_id="c-aang", rating=5, created_at=_BASE_TIME)
    )
    reviews.add(
        _review(
            id="r-2",
            character_id="c-aang",
            rating=4,
            alias="Momo",
            body="La mejor.",
            created_at=_BASE_TIME + timedelta(hours=1),
        )
    )

    result = catalog.list_reviews("c-aang", Pagination(page=1, page_size=10))

    assert result.total == 2
    assert [r.id for r in result.items] == ["r-2", "r-1"]  # más reciente primero
    nueva = result.items[0]
    assert nueva.author_alias == "Momo"  # str plano, no AuthorAlias
    assert nueva.rating == 4  # int plano, no Rating
    assert nueva.body == "La mejor."
