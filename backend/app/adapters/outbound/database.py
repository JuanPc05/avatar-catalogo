"""Engine, fábrica de sesiones y creación del esquema.

La URL de conexión se lee de `config.py` (que a su vez la lee del entorno).
Nada de credenciales ni hosts hardcodeados.
"""

from __future__ import annotations

import time

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session, sessionmaker

from app.adapters.outbound.orm import Base
from app.config import get_settings

_engine: Engine | None = None
_session_factory: sessionmaker[Session] | None = None


def get_engine() -> Engine:
    """Engine único (perezoso) para toda la aplicación."""
    global _engine
    if _engine is None:
        _engine = create_engine(
            get_settings().database_url,
            pool_pre_ping=True,  # descarta conexiones muertas antes de usarlas
            future=True,
        )
    return _engine


def get_session_factory() -> sessionmaker[Session]:
    """Fábrica de sesiones. Cada unidad de trabajo abre una sesión con ella."""
    global _session_factory
    if _session_factory is None:
        _session_factory = sessionmaker(
            bind=get_engine(),
            autoflush=False,          # los repos hacen flush explícito
            expire_on_commit=False,
            future=True,
        )
    return _session_factory


def wait_for_database(
    engine: Engine | None = None,
    *,
    attempts: int = 10,
    delay_seconds: float = 1.0,
) -> None:
    """Reintento simple de conexión al arrancar.

    El contenedor de la base puede existir antes de que MariaDB acepte
    conexiones; en vez de fallar en el primer intento, reintentamos unas
    cuantas veces con una pausa fija.
    """
    eng = engine or get_engine()
    last_error: Exception | None = None
    for attempt in range(1, attempts + 1):
        try:
            with eng.connect() as conn:
                conn.execute(text("SELECT 1"))
            return
        except OperationalError as exc:
            last_error = exc
            if attempt < attempts:
                time.sleep(delay_seconds)
    raise RuntimeError(
        f"La base de datos no aceptó conexiones tras {attempts} intentos"
    ) from last_error


def init_schema(engine: Engine | None = None) -> None:
    """Crea las tablas que aún no existan. Idempotente (`create_all` usa
    `checkfirst=True`), así que es seguro llamarla en cada arranque."""
    eng = engine or get_engine()
    wait_for_database(eng)
    Base.metadata.create_all(eng)
