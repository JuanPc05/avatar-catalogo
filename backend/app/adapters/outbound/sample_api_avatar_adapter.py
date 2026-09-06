"""Adaptador de la fuente externa: SampleAPIs (dataset "avatar").

CAPA ANTICORRUPCIÓN. Este es el ÚNICO archivo que conoce la forma del JSON de
SampleAPIs. Traduce ese JSON a nuestros DTOs neutrales
(`ExternalCharacterSummary` / `ExternalCharacterDetail`); el JSON crudo nunca
sale de aquí.

Forma real observada de `GET /characters` y `GET /characters/{id}` (mismo objeto
en ambos):

    {
      "id": 1,
      "name": "Aang",
      "image": "https://.../aang.png",
      "bio": { "nationality": "Southern Air Temple", "ethnicity": "Air Nomad", ... },
      "physicalDescription": { ... }, "personalInformation": { ... },
      "politicalInformation": { "affiliations": [...] | "NA", ... },
      "chronologicalInformation": { ... }
    }

- NO hay campos `affiliation` ni `description`. Se derivan:
    * affiliation <- bio.nationality  (fallback: bio.ethnicity, luego "")
    * description <- ""  (la fuente no tiene texto descriptivo; no se inventa)
- El dataset se resetea semanalmente y usa centinelas ("NA", "", "\\n") para los
  huecos: se normalizan a ausente.
- `GET /characters/{id}` inexistente -> 404 con body `{}`.
"""

from __future__ import annotations

from typing import Any

import httpx

from app.application.dto import ExternalCharacterDetail, ExternalCharacterSummary

_DEFAULT_TIMEOUT = httpx.Timeout(5.0)

# Cadenas que SampleAPIs usa para "sin dato".
_SENTINELS = {"na", "n/a", "none", "null", "-"}


class CatalogSourceUnavailable(Exception):
    """Fallo de INFRAESTRUCTURA hablando con la fuente externa (red, timeout,
    5xx del upstream, JSON ilegible).

    NO es un `DomainError`: el cliente no hizo nada mal. `adapters/inbound/
    errors.py` la traduce a HTTP 502.
    """


def _clean_str(value: object) -> str | None:
    """Normaliza un valor a `str` no vacío, o `None` si falta / es un centinela."""
    if not isinstance(value, str):
        return None
    stripped = value.strip()
    if not stripped or stripped.lower() in _SENTINELS:
        return None
    return stripped


def _external_id(item: dict[str, Any]) -> str | None:
    raw = item.get("id")
    if isinstance(raw, bool):  # bool es subclase de int; no es un id válido
        return None
    if isinstance(raw, int):
        return str(raw)
    return _clean_str(raw)


def _to_summary(item: dict[str, Any], external_id: str) -> ExternalCharacterSummary:
    return ExternalCharacterSummary(
        external_id=external_id,
        name=_clean_str(item.get("name")) or "",
        image_url=_clean_str(item.get("image")),  # puede ser None
    )


def _to_detail(item: dict[str, Any], external_id: str) -> ExternalCharacterDetail:
    bio = item.get("bio")
    bio = bio if isinstance(bio, dict) else {}
    affiliation = (
        _clean_str(bio.get("nationality")) or _clean_str(bio.get("ethnicity")) or ""
    )
    return ExternalCharacterDetail(
        external_id=external_id,
        name=_clean_str(item.get("name")) or "",
        image_url=_clean_str(item.get("image")) or "",  # el DTO lo exige str
        affiliation=affiliation,
        description="",  # la fuente no tiene descripción
    )


class SampleApiAvatarAdapter:
    """Implementa `CatalogSourcePort` consumiendo SampleAPIs con httpx."""

    def __init__(
        self, *, base_url: str, client: httpx.Client | None = None
    ) -> None:
        self._base_url = base_url.rstrip("/")
        # Si no se inyecta cliente (producción), se crea uno con timeout
        # explícito para no colgarse indefinidamente. En tests se inyecta uno
        # con `httpx.MockTransport`.
        self._client = client if client is not None else httpx.Client(
            timeout=_DEFAULT_TIMEOUT
        )

    # ── CatalogSourcePort ───────────────────────────────────────────────────

    def search(self, query: str) -> list[ExternalCharacterSummary]:
        payload = self._get_json(f"{self._base_url}/characters")
        if not isinstance(payload, list):
            raise CatalogSourceUnavailable(
                "El catálogo externo devolvió una respuesta inesperada"
            )

        needle = query.strip().lower()
        results: list[ExternalCharacterSummary] = []
        for item in payload:
            if not isinstance(item, dict):
                continue
            external_id = _external_id(item)
            if external_id is None:
                continue  # sin id no se puede importar; se ignora
            name = _clean_str(item.get("name")) or ""
            if needle and needle not in name.lower():
                continue
            results.append(_to_summary(item, external_id))
        return results

    def fetch_by_external_id(
        self, external_id: str
    ) -> ExternalCharacterDetail | None:
        response = self._request(f"{self._base_url}/characters/{external_id}")
        if response.status_code == httpx.codes.NOT_FOUND:
            return None
        self._raise_for_upstream(response)

        payload = self._parse_json(response)
        if not isinstance(payload, dict) or not payload:
            return None  # p. ej. body {} -> tratado como no encontrado
        resolved_id = _external_id(payload) or _clean_str(external_id)
        if resolved_id is None:
            return None
        return _to_detail(payload, resolved_id)

    # ── HTTP + errores de infraestructura ──────────────────────────────────

    def _request(self, url: str) -> httpx.Response:
        try:
            return self._client.get(url)
        except httpx.HTTPError as exc:  # timeout, conexión, transporte...
            raise CatalogSourceUnavailable(
                "No se pudo contactar el catálogo externo"
            ) from exc

    @staticmethod
    def _raise_for_upstream(response: httpx.Response) -> None:
        if response.status_code >= 400:
            raise CatalogSourceUnavailable(
                f"El catálogo externo respondió con estado {response.status_code}"
            )

    @staticmethod
    def _parse_json(response: httpx.Response) -> Any:
        try:
            return response.json()
        except ValueError as exc:  # JSON ilegible
            raise CatalogSourceUnavailable(
                "El catálogo externo devolvió una respuesta ilegible"
            ) from exc

    def _get_json(self, url: str) -> Any:
        response = self._request(url)
        self._raise_for_upstream(response)
        return self._parse_json(response)
