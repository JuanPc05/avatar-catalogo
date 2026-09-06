"""Lectura de configuración desde variables de entorno.

Nunca se hardcodean secretos ni URLs: todo viene del entorno (docker-compose lo
inyecta desde `.env`). Un único punto de lectura para toda la app.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

# Valores que son DEFAULTS, no fijos: se pueden sobreescribir por entorno.
# - FRONTEND_ORIGIN: uno o varios orígenes separados por comas (CORS). El
#   navegador distingue "localhost" de "127.0.0.1", así que se permiten ambos
#   en el puerto de Vite por defecto.
# - AVATAR_API_BASE: base de SampleAPIs; docker-compose ya la define.
_DEFAULT_FRONTEND_ORIGIN = "http://localhost:5173,http://127.0.0.1:5173"
_DEFAULT_AVATAR_API_BASE = "https://api.sampleapis.com/avatar"

_REQUIRED = ("DATABASE_URL", "ADMIN_USER", "ADMIN_PASSWORD")


@dataclass(frozen=True)
class Settings:
    database_url: str
    admin_user: str
    admin_password: str
    cors_origins: tuple[str, ...]
    avatar_api_base: str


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
        avatar_api_base=env.get("AVATAR_API_BASE", _DEFAULT_AVATAR_API_BASE).rstrip("/"),
    )
