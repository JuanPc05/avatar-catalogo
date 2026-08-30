"""Tests del Value Object `AuthorAlias`."""

import pytest

from app.domain.exceptions import DomainError, InvalidAuthorAlias
from app.domain.value_objects import AuthorAlias


def test_acepta_un_alias_valido() -> None:
    assert AuthorAlias("Zuko").value == "Zuko"


def test_recorta_espacios_al_construir() -> None:
    assert AuthorAlias("  Zuko  ").value == "Zuko"


def test_acepta_exactamente_40_caracteres() -> None:
    alias = "x" * 40
    assert AuthorAlias(alias).value == alias


@pytest.mark.parametrize("value", ["", "   ", "\t\n"])
def test_rechaza_vacio_o_solo_espacios(value: str) -> None:
    with pytest.raises(InvalidAuthorAlias):
        AuthorAlias(value)


def test_rechaza_mas_de_40_caracteres() -> None:
    with pytest.raises(InvalidAuthorAlias):
        AuthorAlias("x" * 41)


def test_el_limite_se_aplica_tras_recortar() -> None:
    # 40 caracteres reales + espacios alrededor -> válido.
    assert AuthorAlias("  " + "x" * 40 + "  ").value == "x" * 40


def test_rechaza_tipos_que_no_son_cadena() -> None:
    with pytest.raises(InvalidAuthorAlias):
        AuthorAlias(123)  # type: ignore[arg-type]


def test_la_excepcion_es_un_error_de_dominio() -> None:
    with pytest.raises(DomainError):
        AuthorAlias("")


def test_es_inmutable() -> None:
    alias = AuthorAlias("Zuko")
    with pytest.raises(Exception):
        alias.value = "Azula"  # type: ignore[misc]


def test_igualdad_por_valor() -> None:
    assert AuthorAlias("Zuko") == AuthorAlias("Zuko")
    # La normalización hace que valores equivalentes sean iguales.
    assert AuthorAlias("  Zuko ") == AuthorAlias("Zuko")
    assert AuthorAlias("Zuko") != AuthorAlias("Azula")
    assert hash(AuthorAlias("  Zuko ")) == hash(AuthorAlias("Zuko"))
