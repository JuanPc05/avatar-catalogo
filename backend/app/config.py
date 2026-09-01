"""Lectura de configuración desde variables de entorno.

Nunca se hardcodean secretos ni URLs: todo viene del entorno (docker-compose lo
inyecta desde `.env`). Un único punto de lectura para toda la app.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

# Origen del frontend en desarrollo. Es un DEFAULT, no un valor fijo: se puede
# sobreescribir con la variable de entorno FRONTEND_ORIGIN (uno o varios
# orígenes separados por comas).
_DEFAULT_FRONTEND_ORIGIN = "http://localhost:5173"

_REQUIRED = ("DATABASE_URL", "ADMIN_USER", "ADMIN_PASSWORD")


@dataclass(frozen=True)
class Settings:
    database_url: str
    admin_user: str
    admin_password: str
    cors_origins: tuple[str, ...]


def get_settings() -> Settings:
    """Devuelve la configuración leída del entorno.

    Falla ruidosamente si falta alguna variable obligatoria: es mejor no
    arrancar que arrancar a medio configurar.
    """
    env = os.environ
    missing = [name for name in _REQUIRED if not env.get(name)]
    if missing:
        raise RuntimeError(
            "Faltan variables de entorno obligatorias: "
            + ", ".join(missing)
            + " (docker-compose las define a partir de .env)."
        )

    raw_origins = env.get("FRONTEND_ORIGIN", _DEFAULT_FRONTEND_ORIGIN)
    cors_origins = tuple(o.strip() for o in raw_origins.split(",") if o.strip())

    return Settings(
        database_url=env["DATABASE_URL"],
        admin_user=env["ADMIN_USER"],
        admin_password=env["ADMIN_PASSWORD"],
        cors_origins=cors_origins,
    )
