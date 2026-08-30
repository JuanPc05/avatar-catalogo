"""Tests de la entidad `Review`."""

from datetime import datetime, timezone

import pytest

from app.domain.entities import Review
from app.domain.exceptions import DomainError, InvalidReviewBody
from app.domain.value_objects import AuthorAlias, Rating

_CREATED_AT = datetime(2026, 8, 30, 12, 0, tzinfo=timezone.utc)


def _review(**overrides: object) -> Review:
    data: dict[str, object] = dict(
        id="review-1",
        character_id="char-1",
        author_alias=AuthorAlias("Zuko"),
        rating=Rating(4),
        body="Un arco de redención impecable.",
        created_at=_CREATED_AT,
    )
    data.update(overrides)
    return Review(**data)  # type: ignore[arg-type]


def test_construye_con_datos_validos() -> None:
    review = _review()
    assert review.id == "review-1"
    assert review.character_id == "char-1"
    assert review.author_alias == AuthorAlias("Zuko")
    assert review.rating == Rating(4)
    assert review.body == "Un arco de redención impecable."
    assert review.created_at == _CREATED_AT


def test_acepta_body_de_2000_caracteres() -> None:
    body = "x" * 2000
    assert _review(body=body).body == body


@pytest.mark.parametrize("body", ["", "   ", "\n\t"])
def test_rechaza_body_vacio(body: str) -> None:
    with pytest.raises(InvalidReviewBody):
        _review(body=body)


def test_rechaza_body_de_mas_de_2000_caracteres() -> None:
    with pytest.raises(InvalidReviewBody):
        _review(body="x" * 2001)


def test_la_excepcion_es_un_error_de_dominio() -> None:
    with pytest.raises(DomainError):
        _review(body="")


def test_no_valida_la_existencia_del_personaje() -> None:
    # `character_id` puede apuntar a cualquier cosa: esa invariante cruza
    # agregados y se comprueba en la capa de aplicación, no aquí.
    review = _review(character_id="personaje-que-no-existe")
    assert review.character_id == "personaje-que-no-existe"


def test_identidad_por_id() -> None:
    assert _review(body="Texto A") == _review(body="Texto B")
    assert _review(id="review-1") != _review(id="review-2")


def test_hash_por_id() -> None:
    assert hash(_review(rating=Rating(1))) == hash(_review(rating=Rating(5)))
    assert len({_review(id="review-1"), _review(id="review-1"), _review(id="review-2")}) == 2
