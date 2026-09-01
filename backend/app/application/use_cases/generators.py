"""Generadores inyectables: reloj e identificadores.

El dominio y los casos de uso NO leen el reloj ni fabrican ids por su cuenta
(eso es un efecto de entorno). En su lugar reciben una función que lo hace,
inyectada en el constructor:

- `Clock`        -> `() -> datetime` en UTC
- `IdGenerator`  -> `() -> str`

En producción se inyectan `utc_now` y `new_uuid` (definidos aquí). En los tests
se inyectan versiones fijas/predecibles para poder asertar `id` y `created_at`.
"""

from collections.abc import Callable
from datetime import datetime, timezone
from typing import TypeAlias
from uuid import uuid4

Clock: TypeAlias = Callable[[], datetime]
IdGenerator: TypeAlias = Callable[[], str]


def utc_now() -> datetime:
    """Implementación de producción de `Clock`: ahora, con zona horaria UTC."""
    return datetime.now(timezone.utc)


def new_uuid() -> str:
    """Implementación de producción de `IdGenerator`: un UUID4 como texto."""
    return str(uuid4())
