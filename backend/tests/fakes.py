"""Fakes en memoria de los puertos de repositorio.

Sirven para probar los casos de uso más adelante SIN una base de datos real.
Cada uno está respaldado por un `dict`. No heredan del Protocol: el tipado
estructural hace que satisfagan el contrato por tener los métodos con la forma
correcta. Los tests de `tests/application/` comprueban que así es y que el
ida y vuelta (add -> get) funciona, es decir, que los puertos son implementables.
"""

from app.domain.entities import Character, Review


class InMemoryCharacterRepository:
    """Implementación en memoria de `CharacterRepositoryPort`."""

    def __init__(self) -> None:
        self._by_id: dict[str, Character] = {}

    def add(self, character: Character) -> None:
        self._by_id[character.id] = character

    def get_by_id(self, character_id: str) -> Character | None:
        return self._by_id.get(character_id)

    def get_by_external_id(self, external_id: str) -> Character | None:
        # Búsqueda lineal: en un fake de test la cantidad de datos es mínima y
        # la claridad importa más que el índice secundario que sí tendrá MariaDB.
        for character in self._by_id.values():
            if character.external_id == external_id:
                return character
        return None


class InMemoryReviewRepository:
    """Implementación en memoria de `ReviewRepositoryPort`."""

    def __init__(self) -> None:
        self._by_id: dict[str, Review] = {}

    def add(self, review: Review) -> None:
        self._by_id[review.id] = review

    def get_by_id(self, review_id: str) -> Review | None:
        return self._by_id.get(review_id)

    def delete(self, review_id: str) -> None:
        # Borrar algo que no existe es un no-op: el contrato del puerto no pide
        # señalar el caso y así el fake es más simple de usar en los tests.
        self._by_id.pop(review_id, None)
