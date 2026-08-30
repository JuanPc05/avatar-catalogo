"""Value Objects del dominio.

Un Value Object no tiene identidad propia: se define por su valor y es
inmutable. Dos VO con el mismo valor son intercambiables. Se autovalidan al
construirse, de modo que un VO que existe es, por definición, válido
(no hace falta volver a comprobarlo más adelante).

Se implementan como `@dataclass(frozen=True)`:
- `frozen=True` -> inmutable (asignar un atributo lanza `FrozenInstanceError`).
- la dataclass genera `__eq__` y `__hash__` por valor.
- `__post_init__` se ejecuta al final de la construcción: es donde validamos.
"""

from dataclasses import dataclass

from app.domain.exceptions import InvalidAuthorAlias, InvalidRating

RATING_MIN = 1
RATING_MAX = 5
AUTHOR_ALIAS_MAX_LENGTH = 40


@dataclass(frozen=True)
class Rating:
    """Puntuación de una reseña: entero de 1 a 5 inclusive."""

    value: int

    def __post_init__(self) -> None:
        # `bool` es subclase de `int`, así que `True`/`False` pasarían el
        # `isinstance(..., int)`. Lo rechazamos aparte porque usar un booleano
        # como puntuación es casi siempre un error de programación.
        if isinstance(self.value, bool) or not isinstance(self.value, int):
            raise InvalidRating(
                f"Rating debe ser un entero; se recibió {type(self.value).__name__}"
            )
        if not RATING_MIN <= self.value <= RATING_MAX:
            raise InvalidRating(
                f"Rating debe estar entre {RATING_MIN} y {RATING_MAX}; se recibió {self.value}"
            )


@dataclass(frozen=True)
class AuthorAlias:
    """Alias que firma una reseña anónima.

    Cadena no vacía y de como máximo 40 caracteres. Se normaliza con `strip()`
    al construir, y la validación (vacío / largo) se aplica sobre el valor ya
    recortado. Por eso `AuthorAlias("  Zuko ") == AuthorAlias("Zuko")`.
    """

    value: str

    def __post_init__(self) -> None:
        if not isinstance(self.value, str):
            raise InvalidAuthorAlias(
                f"AuthorAlias debe ser una cadena; se recibió {type(self.value).__name__}"
            )
        normalized = self.value.strip()
        if not normalized:
            raise InvalidAuthorAlias("AuthorAlias no puede estar vacío")
        if len(normalized) > AUTHOR_ALIAS_MAX_LENGTH:
            raise InvalidAuthorAlias(
                f"AuthorAlias no puede superar {AUTHOR_ALIAS_MAX_LENGTH} caracteres; "
                f"tiene {len(normalized)}"
            )
        # La instancia es `frozen`; para guardar el valor normalizado hay que
        # saltarse el bloqueo de asignación con `object.__setattr__`. Es el
        # patrón estándar para VO inmutables que normalizan su entrada.
        object.__setattr__(self, "value", normalized)
