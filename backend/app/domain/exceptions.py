"""Errores del dominio.

El dominio define sus PROPIAS excepciones en lugar de lanzar errores genéricos
de un framework. Así las capas externas (aplicación / adaptadores) pueden
capturar `DomainError` y traducirlo a lo que corresponda (p. ej. un 422 HTTP)
sin que el dominio tenga que saber nada de HTTP ni de librerías.
"""


class DomainError(Exception):
    """Base de todas las violaciones de reglas de negocio del dominio."""


class InvalidRating(DomainError):
    """El valor no es una puntuación válida (entero de 1 a 5 inclusive)."""


class InvalidAuthorAlias(DomainError):
    """El alias del autor está vacío o supera el largo máximo permitido."""


class InvalidReviewBody(DomainError):
    """El cuerpo de la reseña está vacío o supera el largo máximo permitido."""


# ── Errores de reglas que orquesta la capa de aplicación ─────────────────────
# Viven aquí (heredando de DomainError) para que las capas externas puedan
# capturarlos igual que al resto, pero las condiciones que los disparan cruzan
# agregados o dependen de puertos, así que se comprueban en los casos de uso,
# no dentro de las entidades.


class CharacterNotFound(DomainError):
    """Se referenció un personaje que no existe en el repositorio."""


class ExternalCharacterNotFound(DomainError):
    """La fuente externa no tiene ningún personaje con ese external_id."""


class CharacterAlreadyImported(DomainError):
    """Ya existe un personaje con ese external_id: no se vuelve a importar."""


class ReviewNotFound(DomainError):
    """Se referenció una reseña que no existe en el repositorio."""
