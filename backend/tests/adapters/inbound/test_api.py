"""Tests de la API con TestClient + fakes en memoria (sin base de datos)."""

from app.application.dto import ExternalCharacterDetail
from app.domain.entities import Character


def _seed_character(
    characters,
    character_id: str = "c-aang",
    *,
    external_id: str | None = None,
    name: str = "Aang",
    affiliation: str = "Air Nomads",
) -> Character:
    character = Character(
        id=character_id,
        external_id=external_id or f"ext-{character_id}",
        name=name,
        image_url="https://example.test/aang.png",
        affiliation=affiliation,
        description="El Avatar.",
    )
    characters.add(character)
    return character


# ─────────────────────────────── Reseñas ────────────────────────────────────


def test_post_resena_valida_201_y_luego_aparece_en_get(client, characters) -> None:
    _seed_character(characters, "c-aang")

    created = client.post(
        "/characters/c-aang/reviews",
        json={"author_alias": "  Zuko  ", "rating": 4, "body": "Gran arco."},
    )
    assert created.status_code == 201
    review_id = created.json()["id"]

    listed = client.get("/characters/c-aang/reviews")
    assert listed.status_code == 200
    payload = listed.json()
    assert payload["total"] == 1
    (item,) = payload["items"]
    assert item["id"] == review_id
    assert item["author_alias"] == "Zuko"  # normalizado por el value object
    assert item["rating"] == 4
    assert item["body"] == "Gran arco."


def test_post_resena_rating_fuera_de_rango_400(client, characters) -> None:
    _seed_character(characters, "c-aang")

    resp = client.post(
        "/characters/c-aang/reviews",
        json={"author_alias": "Zuko", "rating": 9, "body": "x"},
    )

    assert resp.status_code == 400
    assert resp.json()["detail"]


def test_post_resena_personaje_inexistente_404(client) -> None:
    resp = client.post(
        "/characters/no-existe/reviews",
        json={"author_alias": "Zuko", "rating": 4, "body": "x"},
    )

    assert resp.status_code == 404
    assert resp.json()["detail"]


# ─────────────────────────────── Personajes ─────────────────────────────────


def test_get_detalle_inexistente_404(client) -> None:
    resp = client.get("/characters/no-existe")

    assert resp.status_code == 404
    assert resp.json()["detail"]


def test_get_detalle_existente_ok(client, characters) -> None:
    _seed_character(characters, "c-aang")

    resp = client.get("/characters/c-aang")

    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == "c-aang"
    assert data["avg_rating"] is None
    assert data["review_count"] == 0


def test_listado_de_personajes_ok(client, characters) -> None:
    _seed_character(characters, "c-aang", name="Aang")
    _seed_character(characters, "c-katara", name="Katara", external_id="ext-katara")

    resp = client.get("/characters", params={"page": 1, "page_size": 10})

    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 2
    assert {i["id"] for i in body["items"]} == {"c-aang", "c-katara"}


# ──────────────────────────────── Admin ─────────────────────────────────────


def test_admin_sin_credenciales_401(client) -> None:
    resp = client.get("/admin/source/search", params={"q": "aang"})

    assert resp.status_code == 401
    assert resp.headers.get("www-authenticate", "").lower().startswith("basic")


def test_admin_credenciales_incorrectas_401(client) -> None:
    resp = client.get(
        "/admin/source/search", params={"q": "aang"}, auth=("admin", "malo")
    )

    assert resp.status_code == 401


def test_admin_con_credenciales_ok(client, admin_auth) -> None:
    resp = client.get(
        "/admin/source/search", params={"q": "aang"}, auth=admin_auth
    )

    assert resp.status_code == 200
    assert resp.json() == []  # el fake no tiene resultados precargados


def test_import_external_id_ya_existente_409(
    client, characters, catalog_source, admin_auth
) -> None:
    # Ya existe un personaje con ese external_id...
    _seed_character(characters, "c-existente", external_id="ext-aang")
    # ...y la fuente externa también lo tiene (si no, sería 404 antes del 409).
    catalog_source.add_detail(
        ExternalCharacterDetail(
            external_id="ext-aang",
            name="Aang",
            image_url="https://example.test/aang.png",
            affiliation="Air Nomads",
            description="El Avatar.",
        )
    )

    resp = client.post(
        "/admin/characters", json={"external_id": "ext-aang"}, auth=admin_auth
    )

    assert resp.status_code == 409
    assert resp.json()["detail"]


def test_import_exitoso_201(client, characters, catalog_source, admin_auth) -> None:
    catalog_source.add_detail(
        ExternalCharacterDetail(
            external_id="ext-toph",
            name="Toph",
            image_url="https://example.test/toph.png",
            affiliation="Earth Kingdom",
            description="La mejor maestra tierra.",
        )
    )

    resp = client.post(
        "/admin/characters", json={"external_id": "ext-toph"}, auth=admin_auth
    )

    assert resp.status_code == 201
    new_id = resp.json()["id"]
    stored = characters.get_by_external_id("ext-toph")
    assert stored is not None and stored.id == new_id


def test_delete_resena_204(client, characters, reviews, admin_auth) -> None:
    _seed_character(characters, "c-aang")
    created = client.post(
        "/characters/c-aang/reviews",
        json={"author_alias": "Zuko", "rating": 4, "body": "Gran arco."},
    )
    review_id = created.json()["id"]

    deleted = client.request(
        "DELETE", f"/admin/reviews/{review_id}", auth=admin_auth
    )
    assert deleted.status_code == 204
    assert reviews.get_by_id(review_id) is None


def test_delete_resena_inexistente_404(client, admin_auth) -> None:
    resp = client.request(
        "DELETE", "/admin/reviews/no-existe", auth=admin_auth
    )
    assert resp.status_code == 404


def test_admin_search_con_fuente_externa_caida_502(client, admin_auth) -> None:
    from app.adapters.inbound import dependencies as deps
    from app.adapters.outbound.sample_api_avatar_adapter import CatalogSourceUnavailable
    from app.main import app

    class _DownSource:
        def search(self, query: str):
            raise CatalogSourceUnavailable("upstream caído")

        def fetch_by_external_id(self, external_id: str):
            raise CatalogSourceUnavailable("upstream caído")

    # Sustituye el fake del fixture; el propio fixture limpia esta key al salir.
    app.dependency_overrides[deps.get_catalog_source] = lambda: _DownSource()

    resp = client.get("/admin/source/search", params={"q": "a"}, auth=admin_auth)

    assert resp.status_code == 502
    assert resp.json()["detail"]
