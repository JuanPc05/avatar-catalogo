"""Tests del caso de uso `ImportCharacter` (con fakes en memoria)."""

import pytest

from app.application.dto import ExternalCharacterDetail
from app.application.use_cases.import_character import ImportCharacter
from app.domain.entities import Character
from app.domain.exceptions import (
    CharacterAlreadyImported,
    ExternalCharacterNotFound,
)
from tests.fakes import InMemoryCatalogSource


def _detail(external_id: str = "ext-aang") -> ExternalCharacterDetail:
    return ExternalCharacterDetail(
        external_id=external_id,
        name="Aang",
        image_url="https://example.test/aang.png",
        affiliation="Air Nomads",
        description="El Avatar.",
    )


def test_exito_importa_y_devuelve_id(characters, seq_ids) -> None:
    source = InMemoryCatalogSource(details={"ext-aang": _detail("ext-aang")})
    use_case = ImportCharacter(
        source=source, characters=characters, id_generator=seq_ids
    )

    character_id = use_case.execute(external_id="ext-aang")

    assert character_id == "id-1"
    stored = characters.get_by_external_id("ext-aang")
    assert stored is not None
    assert stored.id == "id-1"
    assert stored.external_id == "ext-aang"
    assert stored.name == "Aang"
    assert stored.image_url == "https://example.test/aang.png"
    assert stored.affiliation == "Air Nomads"
    assert stored.description == "El Avatar."


def test_external_id_ya_existente_lanza_already_imported(characters, seq_ids) -> None:
    characters.add(
        Character(
            id="c-existente",
            external_id="ext-aang",
            name="Aang",
            image_url="u",
            affiliation="Air Nomads",
            description="d",
        )
    )
    source = InMemoryCatalogSource(details={"ext-aang": _detail("ext-aang")})
    use_case = ImportCharacter(
        source=source, characters=characters, id_generator=seq_ids
    )

    with pytest.raises(CharacterAlreadyImported):
        use_case.execute(external_id="ext-aang")

    # No se duplicó: sigue siendo el que ya estaba.
    assert characters.get_by_external_id("ext-aang").id == "c-existente"


def test_fuente_sin_resultado_lanza_external_not_found(characters, seq_ids) -> None:
    use_case = ImportCharacter(
        source=InMemoryCatalogSource(details={}),
        characters=characters,
        id_generator=seq_ids,
    )

    with pytest.raises(ExternalCharacterNotFound):
        use_case.execute(external_id="ext-desconocido")

    assert characters.get_by_id("id-1") is None
