"""Caso de uso: eliminar una reseña (admin, moderación)."""

from app.application.ports import ReviewRepositoryPort
from app.domain.exceptions import ReviewNotFound


class DeleteReview:
    """Borra una reseña por id.

    Decisión: la reseña DEBE existir. Si no está, se lanza `ReviewNotFound` en
    vez de tragarse el borrado en silencio; en un flujo de moderación es útil
    saber que el id no correspondía a nada.
    """

    def __init__(self, *, reviews: ReviewRepositoryPort) -> None:
        self._reviews = reviews

    def execute(self, *, review_id: str) -> None:
        if self._reviews.get_by_id(review_id) is None:
            raise ReviewNotFound(f"No existe una reseña con id {review_id!r}")
        self._reviews.delete(review_id)
