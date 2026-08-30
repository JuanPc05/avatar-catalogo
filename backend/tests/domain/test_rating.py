"""Tests del Value Object `Rating`."""

import pytest

from app.domain.exceptions import DomainError, InvalidRating
from app.domain.value_objects import Rating


@pytest.mark.parametrize("value", [1, 2, 3, 4, 5])
def test_acepta_enteros_de_1_a_5(value: int) -> None:
    assert Rating(value).value == value


@pytest.mark.parametrize("value", [0, 6, -1, -5, 100])
def test_rechaza_valores_fuera_de_rango(value: int) -> None:
    with pytest.raises(InvalidRating):
        Rating(value)


def test_la_excepcion_es_un_error_de_dominio() -> None:
    # Las capas externas capturan `DomainError`, no un error de framework.
    with pytest.raises(DomainError):
        Rating(0)


@pytest.mark.parametrize("value", [True, False, 3.0, "3", None])
def test_rechaza_tipos_que_no_son_entero(value: object) -> None:
    with pytest.raises(InvalidRating):
        Rating(value)  # type: ignore[arg-type]


def test_es_inmutable() -> None:
    rating = Rating(4)
    with pytest.raises(Exception):
        rating.value = 5  # type: ignore[misc]


def test_igualdad_por_valor() -> None:
    assert Rating(3) == Rating(3)
    assert Rating(3) != Rating(4)
    # Igual valor -> mismo hash: se puede usar en sets / claves de dict.
    assert hash(Rating(3)) == hash(Rating(3))
    assert len({Rating(3), Rating(3), Rating(5)}) == 2
