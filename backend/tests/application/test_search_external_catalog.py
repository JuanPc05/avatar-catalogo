"""Tests del caso de uso `SearchExternalCatalog` (con fake en memoria)."""

from app.application.dto import ExternalCharacterSummary
from app.application.use_cases.search_external_catalog import SearchExternalCatalog
from tests.fakes import InMemoryCatalogSource


def test_delega_en_la_fuente_y_devuelve_los_resumenes() -> None:
    summaries = [
        ExternalCharacterSummary(external_id="ext-1", name="Aang", image_url=None),
        ExternalCharacterSummary(
            external_id="ext-2", name="Katara", image_url="https://x/k.png"
        ),
    ]
    source = InMemoryCatalogSource(search_results=summaries)
    use_case = SearchExternalCatalog(source=source)

    result = use_case.execute(query="a")

    assert result == summaries
    assert source.search_queries == ["a"]  # se consultó la fuente una vez


def test_sin_resultados_devuelve_lista_vacia() -> None:
    use_case = SearchExternalCatalog(source=InMemoryCatalogSource(search_results=[]))

    assert use_case.execute(query="zzz") == []
