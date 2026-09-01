"""Tests del caso de uso `AddReview` (con fakes en memoria)."""

import pytest

from app.application.use_cases.add_review import AddReview
from app.domain.entities import Character
from app.domain.exceptions import (
    CharacterNotFound,
    InvalidAuthorAlias,
    InvalidRating,
    InvalidReviewBody,
)
from app.domain.value_objects import AuthorAlias, Rating


def _seed_character(characters, char_id: str = "c-aang") -> None:
    characters.add(
        Character(
            id=char_id,
            external_id=f"ext-{char_id}",
            name="Aang",
            image_url="https://example.test/aang.png",
            affiliation="Air Nomads",
            description="El Avatar.",
        )
    )


@pytest.fixture
def add_review(characters, reviews, fixed_clock, seq_ids) -> AddReview:
    return AddReview(
        characters=characters,
        reviews=reviews,
        clock=fixed_clock,
        id_generator=seq_ids,
    )


def test_exito_guarda_la_resena(add_review, characters, reviews, fixed_now) -> None:
    _seed_character(characters, "c-aang")

    review_id = add_review.execute(
        character_id="c-aang",
        author_alias="  Zuko  ",
        rating=4,
        body="Gran arco de redención.",
    )

    assert review_id == "id-1"  # del IdGenerator inyectado
    stored = reviews.get_by_id("id-1")
    assert stored is not None
    assert stored.character_id == "c-aang"
    assert stored.author_alias == AuthorAlias("Zuko")  # normalizado (trim)
    assert stored.rating == Rating(4)
    assert stored.body == "Gran arco de redención."
    assert stored.created_at == fixed_now  # del Clock inyectado


def test_rating_invalido_se_rechaza(add_review, characters, reviews) -> None:
    _seed_character(characters, "c-aang")

    with pytest.raises(InvalidRating):
        add_review.execute(
            character_id="c-aang", author_alias="Zuko", rating=6, body="x"
        )

    assert reviews.get_by_id("id-1") is None  # no se creó nada


def test_alias_invalido_se_rechaza(add_review, characters, reviews) -> None:
    _seed_character(characters, "c-aang")

    with pytest.raises(InvalidAuthorAlias):
        add_review.execute(
            character_id="c-aang", author_alias="   ", rating=3, body="x"
        )

    assert reviews.get_by_id("id-1") is None


def test_body_invalido_se_rechaza(add_review, characters) -> None:
    _seed_character(characters, "c-aang")

    with pytest.raises(InvalidReviewBody):
        add_review.execute(
            character_id="c-aang", author_alias="Zuko", rating=3, body="   "
        )


def test_personaje_inexistente_lanza_character_not_found(add_review, reviews) -> None:
    with pytest.raises(CharacterNotFound):
        add_review.execute(
            character_id="no-existe", author_alias="Zuko", rating=3, body="x"
        )

    assert reviews.get_by_id("id-1") is None
