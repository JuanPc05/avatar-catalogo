"""Fixtures para los tests de integración de persistencia.

Corren contra una MariaDB real, cuya URL se pasa en `TEST_DATABASE_URL`
(p. ej. `mysql+pymysql://root:pass@127.0.0.1:3307/avatar_test`). Si la variable
no está definida, estos tests se marcan como *skipped*: no hay fallback a
SQLite porque el dialecto difiere en cosas que estos tests ejercitan
(AVG -> DECIMAL vs float, aplicación de claves foráneas, collation del LIKE).

Aislamiento entre tests: cada test corre dentro de una transacción sobre una
conexión dedicada y se hace ROLLBACK al terminar, así la base queda limpia.
"""

from __future__ import annotations

import os
from collections.abc import Iterator

import pytest
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.adapters.outbound.orm import Base


@pytest.fixture(scope="session")
def engine() -> Iterator[Engine]:
    url = os.environ.get("TEST_DATABASE_URL")
    if not url:
        pytest.skip(
            "define TEST_DATABASE_URL (MariaDB) para correr los tests de persistencia"
        )
    eng = create_engine(url, future=True, pool_pre_ping=True)
    Base.metadata.create_all(eng)
    try:
        yield eng
    finally:
        Base.metadata.drop_all(eng)
        eng.dispose()


@pytest.fixture
def session(engine: Engine) -> Iterator[Session]:
    connection = engine.connect()
    transaction = connection.begin()
    factory = sessionmaker(
        bind=connection, autoflush=False, expire_on_commit=False, future=True
    )
    sess = factory()
    try:
        yield sess
    finally:
        sess.close()
        # Un IntegrityError durante un flush ya deja la transacción revertida y
        # desasociada de la conexión; solo revertimos si sigue activa.
        if transaction.is_active:
            transaction.rollback()
        connection.close()
