"""Tests de ida y vuelta de los fakes en memoria de los puertos de repositorio.

Prueban que los contratos (`CharacterRepositoryPort`, `ReviewRepositoryPort`)
son implementables: una implementación mínima respaldada por un dict los
satisface y el ciclo add -> get / delete se comporta como se espera.
"""

from datetime import datetime, timezone

from app.application.ports import CharacterRepositoryPort, ReviewRepositoryPort
from app.domain.entities import Character, Review
from app.domain.value_objects import AuthorAlias, Rating
from tests.fakes import InMemoryCharacterRepository, InMemoryReviewRepository

_CREATED_AT = datetime(2026, 8, 30, 12, 0, tzinfo=timezone.utc)


def _character(*, id: str = "char-1", external_id: str = "ext-1") -> Character:
    return Character(
        id=id,
        external_id=external_id,
        name="Aang",
        image_url="https://example.test/aang.png",
        affiliation="Nómadas del Aire",
        description="El último Maestro Aire, el Avatar.",
    )


def _review(*, id: str = "review-1", character_id: str = "char-1") -> Review:
    return Review(
        id=id,
        character_id=character_id,
        author_alias=AuthorAlias("Zuko"),
        rating=Rating(4),
        body="Un arco de redención impecable.",
        created_at=_CREATED_AT,
    )


# ─────────────────────────── CharacterRepositoryPort ─────────────────────────


def test_character_fake_satisface_el_puerto() -> None:
    # Asignación tipada: lo comprueba el analizador estático.
    repo: CharacterRepositoryPort = InMemoryCharacterRepository()
    # Y en runtime, gracias a @runtime_checkable.
    assert isinstance(repo, CharacterRepositoryPort)


def test_character_add_y_get_by_id_devuelve_la_misma_entidad() -> None:
    repo = InMemoryCharacterRepository()
    aang = _character(id="char-1")

    repo.add(aang)

    assert repo.get_by_id("char-1") is aang


def test_character_get_by_id_inexistente_devuelve_none() -> None:
    repo = InMemoryCharacterRepository()
    assert repo.get_by_id("no-existe") is None


def test_character_get_by_external_id_encuentra_por_external_id() -> None:
    repo = InMemoryCharacterRepository()
    aang = _character(id="char-1", external_id="ext-aang")
    katara = _character(id="char-2", external_id="ext-katara")
    repo.add(aang)
    repo.add(katara)

    assert repo.get_by_external_id("ext-katara") is katara


def test_character_get_by_external_id_inexistente_devuelve_none() -> None:
    repo = InMemoryCharacterRepository()
    repo.add(_character(external_id="ext-aang"))
    assert repo.get_by_external_id("ext-otro") is None


# ──────────────────────────── ReviewRepositoryPort ──────────────────────────


def test_review_fake_satisface_el_puerto() -> None:
    repo: ReviewRepositoryPort = InMemoryReviewRepository()
    assert isinstance(repo, ReviewRepositoryPort)


def test_review_add_y_get_by_id_devuelve_la_misma_entidad() -> None:
    repo = InMemoryReviewRepository()
    review = _review(id="review-1")

    repo.add(review)

    assert repo.get_by_id("review-1") is review


def test_review_delete_elimina_la_resena() -> None:
    repo = InMemoryReviewRepository()
    repo.add(_review(id="review-1"))

    repo.delete("review-1")

    assert repo.get_by_id("review-1") is None


def test_review_delete_inexistente_es_noop() -> None:
    repo = InMemoryReviewRepository()
    repo.delete("no-existe")  # no debe lanzar
    assert repo.get_by_id("no-existe") is None
