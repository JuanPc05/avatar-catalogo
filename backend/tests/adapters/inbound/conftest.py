"""Fixtures de los tests de API.

Usan el `TestClient` de FastAPI con `dependency_overrides` para inyectar los
fakes en memoria en lugar de MariaDB: estos tests NO tocan base de datos.
"""

import os

# `app.main` lee configuración al importarse -> fijar el entorno ANTES del import.
# Las credenciales de admin se FUERZAN (no `setdefault`): estos tests asertan
# contra `ADMIN_AUTH`, así que deben ser herméticos aunque el entorno ya traiga
# otras. `DATABASE_URL` no se conecta nunca aquí (las deps van a fakes), basta un
# valor cualquiera.
os.environ.setdefault("DATABASE_URL", "sqlite+pysqlite://")
os.environ["ADMIN_USER"] = "admin"
os.environ["ADMIN_PASSWORD"] = "s3cret-test"
os.environ["FRONTEND_ORIGIN"] = "http://localhost:5173"

from datetime import datetime, timezone  # noqa: E402

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.adapters.inbound import dependencies as deps  # noqa: E402
from app.main import app  # noqa: E402
from tests.fakes import (  # noqa: E402
    InMemoryCatalogRead,
    InMemoryCatalogSource,
    InMemoryCharacterRepository,
    InMemoryReviewRepository,
)

ADMIN_AUTH = ("admin", "s3cret-test")
FIXED_NOW = datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc)


class _SequentialIds:
    """IdGenerator predecible: 'id-1', 'id-2', ..."""

    def __init__(self, prefix: str = "id-") -> None:
        self._prefix = prefix
        self._count = 0

    def __call__(self) -> str:
        self._count += 1
        return f"{self._prefix}{self._count}"


@pytest.fixture
def admin_auth() -> tuple[str, str]:
    return ADMIN_AUTH


@pytest.fixture
def characters() -> InMemoryCharacterRepository:
    return InMemoryCharacterRepository()


@pytest.fixture
def reviews() -> InMemoryReviewRepository:
    return InMemoryReviewRepository()


@pytest.fixture
def catalog_source() -> InMemoryCatalogSource:
    return InMemoryCatalogSource()


@pytest.fixture
def client(
    characters: InMemoryCharacterRepository,
    reviews: InMemoryReviewRepository,
    catalog_source: InMemoryCatalogSource,
):
    catalog_read = InMemoryCatalogRead(characters, reviews)
    clock = lambda: FIXED_NOW  # noqa: E731
    id_generator = _SequentialIds()

    overrides = {
        deps.get_character_repository: lambda: characters,
        deps.get_review_repository: lambda: reviews,
        deps.get_catalog_read: lambda: catalog_read,
        deps.get_catalog_source: lambda: catalog_source,
        deps.get_clock: lambda: clock,
        deps.get_id_generator: lambda: id_generator,
    }
    app.dependency_overrides.update(overrides)
    try:
        yield TestClient(app)
    finally:
        for key in overrides:
            app.dependency_overrides.pop(key, None)
