"""Tests herméticos de `SampleApiAvatarAdapter`: sin red real.

Se inyecta un `httpx.Client` con `httpx.MockTransport`, que responde a cada
petición con lo que el test decida (o lanza para simular fallos de red).
"""

from __future__ import annotations

import os
from collections.abc import Callable

import httpx
import pytest

from app.adapters.outbound.sample_api_avatar_adapter import (
    CatalogSourceUnavailable,
    SampleApiAvatarAdapter,
)
from app.application.dto import ExternalCharacterDetail, ExternalCharacterSummary
from app.application.ports import CatalogSourcePort

_BASE = "https://fake.test/avatar"

# Forma real de SampleAPIs (recortada) + casos límite: centinela "NA", image
# null, y un item sin `bio`.
_LIST_PAYLOAD = [
    {
        "id": 1,
        "name": "Aang",
        "image": "https://img.test/aang.png",
        "bio": {"nationality": "Southern Air Temple", "ethnicity": "Air Nomad"},
    },
    {
        "id": 2,
        "name": "Katara",
        "image": None,
        "bio": {"nationality": "NA", "ethnicity": "Water Tribe"},
    },
    {"id": 3, "name": "Toph"},  # sin bio, sin image
    {"name": "Sin Id"},  # se ignora: no se puede importar
]


def _make_adapter(handler: Callable[[httpx.Request], httpx.Response]) -> SampleApiAvatarAdapter:
    client = httpx.Client(transport=httpx.MockTransport(handler))
    return SampleApiAvatarAdapter(base_url=_BASE, client=client)


def _list_handler(request: httpx.Request) -> httpx.Response:
    assert request.url.path == "/avatar/characters"
    return httpx.Response(200, json=_LIST_PAYLOAD)


def _detail_handler_for(payload: dict[str, object]) -> Callable[[httpx.Request], httpx.Response]:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=payload)

    return handler


# ─────────────────────────────── contrato ──────────────────────────────────


def test_satisface_el_puerto() -> None:
    adapter: CatalogSourcePort = _make_adapter(_list_handler)
    assert isinstance(adapter, CatalogSourcePort)


# ──────────────────────────────── search ───────────────────────────────────


def test_search_sin_query_devuelve_toda_la_lista_mapeada() -> None:
    adapter = _make_adapter(_list_handler)

    result = adapter.search("")

    assert [s.external_id for s in result] == ["1", "2", "3"]  # el sin-id se ignora
    assert all(isinstance(s, ExternalCharacterSummary) for s in result)
    aang, katara, toph = result
    assert aang.name == "Aang"
    assert aang.image_url == "https://img.test/aang.png"
    assert katara.image_url is None  # image: null
    assert toph.image_url is None  # image ausente


def test_search_filtra_por_nombre_case_insensitive_substring() -> None:
    adapter = _make_adapter(_list_handler)

    assert [s.name for s in adapter.search("ka")] == ["Katara"]
    assert [s.name for s in adapter.search("A")] == ["Aang", "Katara"]  # substring, ci
    assert adapter.search("zuko") == []


# ────────────────────────── fetch_by_external_id ───────────────────────────


def test_fetch_mapea_el_detalle() -> None:
    adapter = _make_adapter(_detail_handler_for(_LIST_PAYLOAD[0]))

    detail = adapter.fetch_by_external_id("1")

    assert detail == ExternalCharacterDetail(
        external_id="1",
        name="Aang",
        image_url="https://img.test/aang.png",
        affiliation="Southern Air Temple",  # <- bio.nationality
        description="",  # la fuente no tiene descripción
    )


def test_fetch_campos_faltantes_o_centinela_no_rompen() -> None:
    # Katara: nationality "NA" -> cae a ethnicity; image null -> "" (el DTO exige str).
    katara = _make_adapter(_detail_handler_for(_LIST_PAYLOAD[1])).fetch_by_external_id("2")
    assert katara is not None
    assert katara.affiliation == "Water Tribe"
    assert katara.image_url == ""

    # Toph: sin bio, sin image -> affiliation "" e image_url "".
    toph = _make_adapter(_detail_handler_for(_LIST_PAYLOAD[2])).fetch_by_external_id("3")
    assert toph is not None
    assert toph.affiliation == ""
    assert toph.image_url == ""
    assert toph.description == ""


def test_fetch_404_devuelve_none_sin_excepcion() -> None:
    adapter = _make_adapter(lambda _req: httpx.Response(404, json={}))

    assert adapter.fetch_by_external_id("999999") is None


def test_fetch_body_vacio_devuelve_none() -> None:
    adapter = _make_adapter(lambda _req: httpx.Response(200, json={}))

    assert adapter.fetch_by_external_id("1") is None


# ──────────────────── fallos de infraestructura -> 502 ─────────────────────


def test_error_de_red_lanza_catalog_source_unavailable() -> None:
    def boom(_req: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("sin ruta al host")

    adapter = _make_adapter(boom)

    with pytest.raises(CatalogSourceUnavailable):
        adapter.search("")
    with pytest.raises(CatalogSourceUnavailable):
        adapter.fetch_by_external_id("1")


def test_timeout_lanza_catalog_source_unavailable() -> None:
    def slow(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("demasiado lento", request=request)

    adapter = _make_adapter(slow)

    with pytest.raises(CatalogSourceUnavailable):
        adapter.fetch_by_external_id("1")


def test_5xx_del_upstream_lanza_catalog_source_unavailable() -> None:
    adapter = _make_adapter(lambda _req: httpx.Response(503, text="mantenimiento"))

    with pytest.raises(CatalogSourceUnavailable):
        adapter.search("")
    with pytest.raises(CatalogSourceUnavailable):
        adapter.fetch_by_external_id("1")


def test_json_ilegible_lanza_catalog_source_unavailable() -> None:
    adapter = _make_adapter(
        lambda _req: httpx.Response(
            200, content=b"<<no soy json>>", headers={"content-type": "application/json"}
        )
    )

    with pytest.raises(CatalogSourceUnavailable):
        adapter.search("")


def test_lista_con_forma_inesperada_lanza_catalog_source_unavailable() -> None:
    adapter = _make_adapter(lambda _req: httpx.Response(200, json={"no": "es una lista"}))

    with pytest.raises(CatalogSourceUnavailable):
        adapter.search("")


# ─────────────────────── test EN VIVO (opt-in) ─────────────────────────────


@pytest.mark.skipif(
    not os.environ.get("RUN_LIVE_EXTERNAL"),
    reason="define RUN_LIVE_EXTERNAL=1 para pegarle a SampleAPIs de verdad",
)
def test_en_vivo_contra_sampleapis() -> None:
    adapter = SampleApiAvatarAdapter(base_url="https://api.sampleapis.com/avatar")

    todos = adapter.search("")
    assert todos, "la lista no debería venir vacía"

    detalle = adapter.fetch_by_external_id(todos[0].external_id)
    assert detalle is not None
    assert detalle.name == todos[0].name
    assert adapter.fetch_by_external_id("999999") is None
