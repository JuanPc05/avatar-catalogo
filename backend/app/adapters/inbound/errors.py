"""Traducción centralizada de excepciones a respuestas HTTP.

El dominio lanza `DomainError` (y subclases) sin saber nada de códigos HTTP; los
adaptadores de salida lanzan sus propios errores de infraestructura. Aquí, y
solo aquí, se decide qué código le corresponde a cada uno. Toda respuesta de
error usa el modelo uniforme `ErrorResponse` (`{ "detail": ... }`).
"""

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.adapters.inbound.schemas import ErrorResponse
from app.adapters.outbound.sample_api_avatar_adapter import CatalogSourceUnavailable
from app.domain.exceptions import (
    CharacterAlreadyImported,
    CharacterNotFound,
    DomainError,
    ExternalCharacterNotFound,
    InvalidAuthorAlias,
    InvalidRating,
    InvalidReviewBody,
    ReviewNotFound,
)


def _error(status_code: int, detail: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code, content=ErrorResponse(detail=detail).model_dump()
    )


async def _not_found(_: Request, exc: Exception) -> JSONResponse:
    return _error(status.HTTP_404_NOT_FOUND, str(exc))


async def _conflict(_: Request, exc: Exception) -> JSONResponse:
    return _error(status.HTTP_409_CONFLICT, str(exc))


async def _bad_request(_: Request, exc: Exception) -> JSONResponse:
    return _error(status.HTTP_400_BAD_REQUEST, str(exc))


async def _bad_gateway(_: Request, exc: Exception) -> JSONResponse:
    return _error(status.HTTP_502_BAD_GATEWAY, str(exc))


def register_exception_handlers(app: FastAPI) -> None:
    # Recurso inexistente.
    for exc_type in (CharacterNotFound, ExternalCharacterNotFound, ReviewNotFound):
        app.add_exception_handler(exc_type, _not_found)

    # Conflicto de estado (ya existe).
    app.add_exception_handler(CharacterAlreadyImported, _conflict)

    # Validación de value objects (rating / alias / body inválidos).
    for exc_type in (InvalidRating, InvalidAuthorAlias, InvalidReviewBody):
        app.add_exception_handler(exc_type, _bad_request)

    # Cualquier otra DomainError no mapeada -> 400 (NO 500): que una regla de
    # negocio llegue sin manejar significa "la petición viola una regla", no
    # "el servidor se rompió". Las excepciones que NO son DomainError siguen
    # cayendo en el 500 por defecto de FastAPI.
    app.add_exception_handler(DomainError, _bad_request)

    # Fallo de infraestructura hablando con la fuente externa: no es culpa del
    # cliente -> 502 Bad Gateway.
    app.add_exception_handler(CatalogSourceUnavailable, _bad_gateway)
