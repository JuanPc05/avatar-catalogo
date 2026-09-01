"""Caso de uso: buscar personajes en la fuente externa (admin)."""

from app.application.dto import ExternalCharacterSummary
from app.application.ports import CatalogSourcePort


class SearchExternalCatalog:
    """Consulta sin efectos secundarios: delega en la fuente externa.

    Existe como caso de uso (y no como llamada directa al puerto desde el borde
    HTTP) porque es una operación de ADMIN sobre la fuente externa, no una
    lectura del catálogo del usuario; mantenerla aquí deja ese límite explícito.
    """

    def __init__(self, *, source: CatalogSourcePort) -> None:
        self._source = source

    def execute(self, *, query: str) -> list[ExternalCharacterSummary]:
        return self._source.search(query)
