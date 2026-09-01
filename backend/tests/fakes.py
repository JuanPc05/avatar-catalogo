"""Fakes en memoria de los puertos.

Sirven para probar los casos de uso SIN base de datos ni red. Cada uno está
respaldado por un `dict`/`list`. No heredan del Protocol: el tipado estructural
hace que satisfagan el contrato por tener los métodos con la forma correcta.
Los tests de `tests/application/` comprueban que así es y que la lógica que los
usa se comporta como se espera.
"""

from app.application.dto import ExternalCharacterDetail, ExternalCharacterSummary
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


class InMemoryCatalogSource:
    """Implementación en memoria de `CatalogSourcePort` (la API externa).

    Se precarga con los detalles y los resultados de búsqueda que el test
    necesite. Registra las consultas de `search` para poder asertarlas.
    """

    def __init__(
        self,
        *,
        details: dict[str, ExternalCharacterDetail] | None = None,
        search_results: list[ExternalCharacterSummary] | None = None,
    ) -> None:
        self._details: dict[str, ExternalCharacterDetail] = dict(details or {})
        self._search_results: list[ExternalCharacterSummary] = list(search_results or [])
        self.search_queries: list[str] = []

    def search(self, query: str) -> list[ExternalCharacterSummary]:
        self.search_queries.append(query)
        return list(self._search_results)

    def fetch_by_external_id(self, external_id: str) -> ExternalCharacterDetail | None:
        return self._details.get(external_id)
