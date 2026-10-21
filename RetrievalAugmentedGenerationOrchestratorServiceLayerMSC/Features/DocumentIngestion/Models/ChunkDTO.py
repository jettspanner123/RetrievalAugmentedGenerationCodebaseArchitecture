from uuid import UUID

from Models.DTOs.ApplicationBaseDTO import ApplicationBaseDTO


class ChunkDTO(ApplicationBaseDTO):
    """
    Data Transfer Object representing a single text chunk of an ingested document.
    """

    Id: UUID
    ChunkIndex: int
    Content: str
    TokenCount: int
