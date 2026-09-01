"""Rutas de administración. TODO el router está protegido por `require_admin`."""

from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, status

from app.adapters.inbound.dependencies import (
    DeleteReviewDep,
    ImportCharacterDep,
    SearchExternalCatalogDep,
)
from app.adapters.inbound.schemas import (
    CharacterImportedResponse,
    ExternalCharacterSummaryResponse,
    ImportCharacterRequest,
)
from app.adapters.inbound.security import require_admin

router = APIRouter(
    prefix="/admin",
    tags=["admin"],
    dependencies=[Depends(require_admin)],  # aplica a todas las rutas de abajo
)


@router.get(
    "/source/search", response_model=list[ExternalCharacterSummaryResponse]
)
def search_source(
    use_case: SearchExternalCatalogDep,
    q: Annotated[str, Query(min_length=1)],
) -> list[ExternalCharacterSummaryResponse]:
    summaries = use_case.execute(query=q)
    return [ExternalCharacterSummaryResponse.model_validate(s) for s in summaries]


@router.post(
    "/characters",
    status_code=status.HTTP_201_CREATED,
    response_model=CharacterImportedResponse,
)
def import_character(
    use_case: ImportCharacterDep,
    payload: ImportCharacterRequest,
) -> CharacterImportedResponse:
    character_id = use_case.execute(external_id=payload.external_id)
    return CharacterImportedResponse(id=character_id)


@router.delete("/reviews/{review_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_review(
    use_case: DeleteReviewDep,
    review_id: Annotated[str, Path()],
) -> None:
    use_case.execute(review_id=review_id)
