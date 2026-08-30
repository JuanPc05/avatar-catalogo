"""Puertos de la capa de aplicación.

Un puerto es un contrato: el equivalente idiomático en Python a una `interface`
de Java. Se expresan como `typing.Protocol`, de modo que cualquier clase con los
métodos de la forma correcta lo satisface (tipado estructural), sin heredar de
nada. Los métodos no tienen lógica: su cuerpo es `...`.

Los casos de uso dependen SIEMPRE del puerto, nunca de un adaptador concreto.
Los adaptadores reales (MariaDB, cliente HTTP de la API externa) se implementan
en `app/adapters/` y se inyectan en `main.py`.

`@runtime_checkable` permite comprobar con `isinstance()` que una implementación
expone los métodos del puerto (útil en los tests; no valida las firmas).

Solo librería estándar: `typing`. Importa del dominio y de los DTOs, nunca al revés.
"""

from typing import Protocol, runtime_checkable

from app.application.dto import (
    CharacterDetail,
    CharacterFilter,
    CharacterListItem,
    ExternalCharacterDetail,
    ExternalCharacterSummary,
    Pagination,
    PagedResult,
    ReviewView,
    SortSpec,
)
from app.domain.entities import Character, Review

# ───────────────────── Lado de comando / persistencia ────────────────────────
# Devuelven ENTIDADES de dominio (se usan para aplicar invariantes al escribir).


@runtime_checkable
class CharacterRepositoryPort(Protocol):
    def add(self, character: Character) -> None: ...

    def get_by_id(self, character_id: str) -> Character | None: ...

    def get_by_external_id(self, external_id: str) -> Character | None: ...


@runtime_checkable
class ReviewRepositoryPort(Protocol):
    def add(self, review: Review) -> None: ...

    def get_by_id(self, review_id: str) -> Review | None: ...

    def delete(self, review_id: str) -> None: ...


# ─────────────────────────── Lado de lectura (CQRS) ──────────────────────────
# Devuelve DTOs de lectura, NO entidades: no reconstruye agregados.


@runtime_checkable
class CatalogReadPort(Protocol):
    def list_characters(
        self,
        filter: CharacterFilter,
        page: Pagination,
        sort: SortSpec,
    ) -> PagedResult[CharacterListItem]: ...

    def get_character_detail(self, character_id: str) -> CharacterDetail | None: ...

    def list_reviews(
        self,
        character_id: str,
        page: Pagination,
    ) -> PagedResult[ReviewView]: ...


# ─────────────────────────────── Fuente externa ──────────────────────────────
# Devuelve DTOs neutrales nuestros, NUNCA el JSON crudo de la API externa.


@runtime_checkable
class CatalogSourcePort(Protocol):
    def search(self, query: str) -> list[ExternalCharacterSummary]: ...

    def fetch_by_external_id(
        self, external_id: str
    ) -> ExternalCharacterDetail | None: ...
