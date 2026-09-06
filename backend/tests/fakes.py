"""Fakes en memoria de los puertos.

Sirven para probar los casos de uso SIN base de datos ni red. Cada uno está
respaldado por un `dict`/`list`. No heredan del Protocol: el tipado estructural
hace que satisfagan el contrato por tener los métodos con la forma correcta.
Los tests de `tests/application/` comprueban que así es y que la lógica que los
usa se comporta como se espera.
"""

from app.application.dto import (
    CharacterDetail,
    CharacterFilter,
    CharacterListItem,
    ExternalCharacterDetail,
    ExternalCharacterSummary,
    PagedResult,
    Pagination,
    ReviewView,
    SortDirection,
    SortField,
    SortSpec,
)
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

    # -- helpers para los tests ---------------------------------------------

    def add_detail(self, detail: ExternalCharacterDetail) -> None:
        self._details[detail.external_id] = detail

    def set_search_results(self, results: list[ExternalCharacterSummary]) -> None:
        self._search_results = list(results)


class InMemoryCatalogRead:
    """Implementación en memoria de `CatalogReadPort`, apoyada en los repos fake.

    Reproduce lo esencial del adaptador SQL: `avg_rating` None cuando no hay
    reseñas, reseñas más recientes primero, paginación con `total`. El orden
    exacto de los NULL y el redondeo de AVG los cubren los tests de integración
    con MariaDB, no este fake.
    """

    def __init__(
        self,
        characters: InMemoryCharacterRepository,
        reviews: InMemoryReviewRepository,
    ) -> None:
        self._characters = characters
        self._reviews = reviews

    def _aggregate(self, character_id: str) -> tuple[float | None, int]:
        ratings = [
            review.rating.value
            for review in self._reviews._by_id.values()
            if review.character_id == character_id
        ]
        if not ratings:
            return None, 0
        return sum(ratings) / len(ratings), len(ratings)

    def list_characters(
        self, filter: CharacterFilter, page: Pagination, sort: SortSpec
    ) -> PagedResult[CharacterListItem]:
        chars = list(self._characters._by_id.values())
        if filter.name is not None:
            needle = filter.name.lower()
            chars = [c for c in chars if needle in c.name.lower()]
        if filter.affiliation is not None:
            needle_aff = filter.affiliation.lower()
            chars = [c for c in chars if needle_aff in c.affiliation.lower()]

        def key(character: Character) -> tuple[int, object]:
            avg = self._aggregate(character.id)[0]
            if sort.field is SortField.AVG_RATING:
                return (0 if avg is None else 1, avg or 0.0)
            if sort.field is SortField.CREATED_AT:
                # El dominio Character no tiene created_at: orden estable por id.
                return (0, character.id)
            return (0, character.name)

        chars.sort(key=key, reverse=sort.direction is SortDirection.DESC)

        total = len(chars)
        start = (page.page - 1) * page.page_size
        window = chars[start : start + page.page_size]
        items = []
        for character in window:
            avg, count = self._aggregate(character.id)
            items.append(
                CharacterListItem(
                    id=character.id,
                    name=character.name,
                    image_url=character.image_url,
                    affiliation=character.affiliation,
                    avg_rating=avg,
                    review_count=count,
                )
            )
        return PagedResult(
            items=items, total=total, page=page.page, page_size=page.page_size
        )

    def get_character_detail(self, character_id: str) -> CharacterDetail | None:
        character = self._characters._by_id.get(character_id)
        if character is None:
            return None
        avg, count = self._aggregate(character_id)
        return CharacterDetail(
            id=character.id,
            name=character.name,
            image_url=character.image_url,
            affiliation=character.affiliation,
            description=character.description,
            avg_rating=avg,
            review_count=count,
        )

    def list_reviews(
        self, character_id: str, page: Pagination
    ) -> PagedResult[ReviewView]:
        rows = [
            review
            for review in self._reviews._by_id.values()
            if review.character_id == character_id
        ]
        # created_at DESC, id ASC (sort estable: primero por id, luego por fecha).
        rows.sort(key=lambda r: r.id)
        rows.sort(key=lambda r: r.created_at, reverse=True)

        total = len(rows)
        start = (page.page - 1) * page.page_size
        window = rows[start : start + page.page_size]
        items = [
            ReviewView(
                id=r.id,
                author_alias=r.author_alias.value,
                rating=r.rating.value,
                body=r.body,
                created_at=r.created_at,
            )
            for r in window
        ]
        return PagedResult(
            items=items, total=total, page=page.page, page_size=page.page_size
        )
