"""Lectura de configuración desde variables de entorno.

Nunca se hardcodean secretos ni URLs: todo viene del entorno (docker-compose lo
inyecta desde `.env`). En esta fase la persistencia solo necesita la URL de la
base de datos; el resto de ajustes (admin, API externa) se añadirán cuando toque.
"""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    database_url: str


def get_settings() -> Settings:
    """Devuelve la configuración leída del entorno.

    Falla ruidosamente si falta `DATABASE_URL`: es mejor no arrancar que
    arrancar apuntando a ninguna base.
    """
    try:
        database_url = os.environ["DATABASE_URL"]
    except KeyError:
        raise RuntimeError(
            "Falta la variable de entorno DATABASE_URL "
            "(la define docker-compose a partir de .env)."
        ) from None
    return Settings(database_url=database_url)
