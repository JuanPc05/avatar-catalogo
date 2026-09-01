"""Caso de uso: importar un personaje de la fuente externa a nuestro catálogo (admin)."""

from app.application.ports import CatalogSourcePort, CharacterRepositoryPort
from app.application.use_cases.generators import IdGenerator
from app.domain.entities import Character
from app.domain.exceptions import CharacterAlreadyImported, ExternalCharacterNotFound


class ImportCharacter:
    """Materializa en el repositorio un personaje que vive en la API externa.

    No inyecta `Clock`: la entidad `Character` de dominio no tiene `created_at`
    (esa columna la rellena la capa de persistencia).
    """

    def __init__(
        self,
        *,
        source: CatalogSourcePort,
        characters: CharacterRepositoryPort,
        id_generator: IdGenerator,
    ) -> None:
        self._source = source
        self._characters = characters
        self._id_generator = id_generator

    def execute(self, *, external_id: str) -> str:
        # 1) Traer el detalle neutral desde la fuente externa.
        detail = self._source.fetch_by_external_id(external_id)
        if detail is None:
            raise ExternalCharacterNotFound(
                f"La fuente externa no tiene un personaje con external_id {external_id!r}"
            )

        # 2) Deduplicación: si ya lo importamos, fallar explícito (más didáctico
        #    que un upsert silencioso).
        if self._characters.get_by_external_id(external_id) is not None:
            raise CharacterAlreadyImported(
                f"El personaje con external_id {external_id!r} ya fue importado"
            )

        # 3) Mapear el DTO externo a una entidad de dominio; el `id` lo da el
        #    generador inyectado. Usamos el `external_id` de entrada (el mismo
        #    con el que se dedujo el duplicado).
        character = Character(
            id=self._id_generator(),
            external_id=external_id,
            name=detail.name,
            image_url=detail.image_url,
            affiliation=detail.affiliation,
            description=detail.description,
        )
        self._characters.add(character)

        return character.id
