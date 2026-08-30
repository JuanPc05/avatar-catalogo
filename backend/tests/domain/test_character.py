"""Tests de la entidad `Character`."""

from app.domain.entities import Character


def _character(**overrides: str) -> Character:
    data = dict(
        id="char-1",
        external_id="ext-1",
        name="Aang",
        image_url="https://example.test/aang.png",
        affiliation="Nómadas del Aire",
        description="El último Maestro Aire, el Avatar.",
    )
    data.update(overrides)
    return Character(**data)  # type: ignore[arg-type]


def test_construye_con_datos_validos() -> None:
    character = _character()
    assert character.id == "char-1"
    assert character.external_id == "ext-1"
    assert character.name == "Aang"
    assert character.image_url == "https://example.test/aang.png"
    assert character.affiliation == "Nómadas del Aire"
    assert character.description == "El último Maestro Aire, el Avatar."


def test_identidad_por_id() -> None:
    # Mismo id, distintos atributos -> es el mismo personaje.
    assert _character(name="Aang") == _character(name="Twinkle Toes")
    # Distinto id -> personajes distintos.
    assert _character(id="char-1") != _character(id="char-2")


def test_hash_por_id() -> None:
    assert hash(_character(name="Aang")) == hash(_character(name="Otro"))
    assert len({_character(id="char-1"), _character(id="char-1"), _character(id="char-2")}) == 2


def test_no_es_igual_a_objetos_de_otro_tipo() -> None:
    assert _character() != "char-1"
