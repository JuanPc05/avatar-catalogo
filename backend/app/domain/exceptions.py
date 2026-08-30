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
