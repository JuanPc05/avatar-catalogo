"""Entidades del dominio.

Una entidad SÍ tiene identidad propia: dos entidades son "la misma" si
comparten su identificador, aunque el resto de sus atributos difiera. Aquí la
identidad es siempre el campo `id`.

El `id` (y en `Review` también `created_at`) se recibe ya construido: el
dominio no genera identificadores ni lee el reloj del sistema: eso es I/O y lo
aporta la capa de aplicación. Son clases planas de Python, sin frameworks.

Los constructores son *keyword-only* (el `*` inicial): con varios campos `str`
seguidos, obligar a nombrarlos evita bugs silenciosos por orden de argumentos.
"""

from datetime import datetime

from app.domain.exceptions import InvalidReviewBody
from app.domain.value_objects import AuthorAlias, Rating

REVIEW_BODY_MAX_LENGTH = 2000


class Character:
    """Personaje del catálogo de Avatar.

    `id` es la identidad (lo asigna la capa de aplicación al importar).
    `external_id` es el identificador en la fuente externa; se guarda como un
    atributo más y la unicidad/deduplicación se resuelve fuera del dominio.
    """

    def __init__(
        self,
        *,
        id: str,
        external_id: str,
        name: str,
        image_url: str,
        affiliation: str,
        description: str,
    ) -> None:
        self.id = id
        self.external_id = external_id
        self.name = name
        self.image_url = image_url
        self.affiliation = affiliation
        self.description = description

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Character):
            return NotImplemented
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)

    def __repr__(self) -> str:
        return f"Character(id={self.id!r}, name={self.name!r})"


class Review:
    """Reseña anónima sobre un personaje.

    Invariantes que se validan aquí (afectan solo a este agregado):
    - `body` no vacío y de como máximo 2000 caracteres.

    Lo que NO se valida aquí a propósito: que `character_id` corresponda a un
    personaje existente. Esa regla cruza dos agregados (Review <-> Character) y
    vive en el caso de uso de la capa de aplicación, no en la entidad.

    `author_alias` y `rating` llegan como Value Objects ya validados, así que
    no hay que volver a comprobarlos.
    """

    def __init__(
        self,
        *,
        id: str,
        character_id: str,
        author_alias: AuthorAlias,
        rating: Rating,
        body: str,
        created_at: datetime,
    ) -> None:
        # A diferencia de `AuthorAlias`, el contrato no pide normalizar el
        # `body`, así que se guarda tal cual. Solo se exige que tenga contenido
        # visible (no puede ser espacios en blanco) y que no exceda el máximo.
        if not isinstance(body, str) or not body.strip():
            raise InvalidReviewBody("El cuerpo de la reseña no puede estar vacío")
        if len(body) > REVIEW_BODY_MAX_LENGTH:
            raise InvalidReviewBody(
                f"El cuerpo de la reseña no puede superar {REVIEW_BODY_MAX_LENGTH} "
                f"caracteres; tiene {len(body)}"
            )

        self.id = id
        self.character_id = character_id
        self.author_alias = author_alias
        self.rating = rating
        self.body = body
        self.created_at = created_at

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Review):
            return NotImplemented
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)

    def __repr__(self) -> str:
        return f"Review(id={self.id!r}, character_id={self.character_id!r})"
