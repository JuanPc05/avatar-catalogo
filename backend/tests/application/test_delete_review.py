"""Tests del caso de uso `DeleteReview` (con fakes en memoria)."""

from datetime import datetime, timezone

import pytest

from app.application.use_cases.delete_review import DeleteReview
from app.domain.entities import Review
from app.domain.exceptions import ReviewNotFound
from app.domain.value_objects import AuthorAlias, Rating


def _seed_review(reviews, review_id: str = "r-1") -> None:
    reviews.add(
        Review(
            id=review_id,
            character_id="c-aang",
            author_alias=AuthorAlias("Zuko"),
            rating=Rating(4),
            body="Gran arco.",
            created_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        )
    )


def test_elimina_la_resena(reviews) -> None:
    _seed_review(reviews, "r-1")

    DeleteReview(reviews=reviews).execute(review_id="r-1")

    assert reviews.get_by_id("r-1") is None


def test_resena_inexistente_lanza_review_not_found(reviews) -> None:
    with pytest.raises(ReviewNotFound):
        DeleteReview(reviews=reviews).execute(review_id="no-existe")
