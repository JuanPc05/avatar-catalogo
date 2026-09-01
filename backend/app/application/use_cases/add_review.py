"""Caso de uso: añadir una reseña anónima a un personaje (invitado)."""

from app.application.ports import CharacterRepositoryPort, ReviewRepositoryPort
from app.application.use_cases.generators import Clock, IdGenerator
from app.domain.entities import Review
from app.domain.exceptions import CharacterNotFound
from app.domain.value_objects import AuthorAlias, Rating


class AddReview:
    """Orquesta la creación de una `Review`.

    Depende de los puertos (Protocol) inyectados, nunca de clases concretas.
    """

    def __init__(
        self,
        *,
        characters: CharacterRepositoryPort,
        reviews: ReviewRepositoryPort,
        clock: Clock,
        id_generator: IdGenerator,
    ) -> None:
        self._characters = characters
        self._reviews = reviews
        self._clock = clock
        self._id_generator = id_generator

    def execute(
        self,
        *,
        character_id: str,
        author_alias: str,
        rating: int,
        body: str,
    ) -> str:
        # 1) Value objects: se autovalidan. Si el alias o la puntuación son
        #    inválidos, la excepción de dominio (InvalidAuthorAlias / InvalidRating)
        #    se propaga tal cual.
        alias = AuthorAlias(author_alias)
        score = Rating(rating)

        # 2) Invariante que CRUZA agregados (Review -> Character existente): por
        #    eso se comprueba aquí y no dentro de la entidad `Review`.
        if self._characters.get_by_id(character_id) is None:
            raise CharacterNotFound(
                f"No existe un personaje con id {character_id!r}"
            )

        # 3) `id` y `created_at` vienen de los generadores inyectados. La
        #    validación de `body` la hace el constructor de `Review`
        #    (InvalidReviewBody si está vacío o supera el máximo).
        review = Review(
            id=self._id_generator(),
            character_id=character_id,
            author_alias=alias,
            rating=score,
            body=body,
            created_at=self._clock(),
        )
        self._reviews.add(review)

        return review.id
