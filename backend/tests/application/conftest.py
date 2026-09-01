"""Fixtures compartidas de los tests de la capa de aplicación.

Todo en memoria: fakes de los puertos + generadores predecibles (`Clock` fijo,
`IdGenerator` secuencial) para poder asertar `id` y `created_at`.
"""

from datetime import datetime, timezone

import pytest

from app.application.use_cases.generators import Clock, IdGenerator
from tests.fakes import InMemoryCharacterRepository, InMemoryReviewRepository

FIXED_NOW = datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc)


@pytest.fixture
def fixed_now() -> datetime:
    return FIXED_NOW


@pytest.fixture
def fixed_clock(fixed_now: datetime) -> Clock:
    """`Clock` que siempre devuelve el mismo instante."""
    return lambda: fixed_now


class SequentialIds:
    """`IdGenerator` predecible: 'id-1', 'id-2', 'id-3', ..."""

    def __init__(self, prefix: str = "id-") -> None:
        self._prefix = prefix
        self._count = 0

    def __call__(self) -> str:
        self._count += 1
        return f"{self._prefix}{self._count}"


@pytest.fixture
def seq_ids() -> IdGenerator:
    return SequentialIds()


@pytest.fixture
def characters() -> InMemoryCharacterRepository:
    return InMemoryCharacterRepository()


@pytest.fixture
def reviews() -> InMemoryReviewRepository:
    return InMemoryReviewRepository()
