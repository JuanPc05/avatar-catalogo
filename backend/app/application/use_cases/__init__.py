"""Casos de uso: la lógica de aplicación que orquesta dominio + puertos.

Python puro. No importa fastapi, sqlalchemy, httpx ni pydantic. Cada caso de
uso recibe por el constructor los puertos que necesita, tipados como los
`Protocol` de `app/application/ports.py` (nunca una clase concreta), más los
generadores inyectables (`Clock`, `IdGenerator`).

Solo lado de comando. Las CONSULTAS de lectura (listar personajes, detalle,
listar reseñas) NO tienen caso de uso: son un passthrough trivial a
`CatalogReadPort`, que ya devuelve DTOs de lectura. La capa de entrada (paso 5)
llamará a ese puerto directamente. Si alguna lectura llega a necesitar lógica
(permisos, enriquecimiento), se le añadirá su caso de uso entonces.
"""

from app.application.use_cases.add_review import AddReview
from app.application.use_cases.delete_review import DeleteReview
from app.application.use_cases.generators import (
    Clock,
    IdGenerator,
    new_uuid,
    utc_now,
)
from app.application.use_cases.import_character import ImportCharacter
from app.application.use_cases.search_external_catalog import SearchExternalCatalog

__all__ = [
    "AddReview",
    "Clock",
    "DeleteReview",
    "IdGenerator",
    "ImportCharacter",
    "SearchExternalCatalog",
    "new_uuid",
    "utc_now",
]
