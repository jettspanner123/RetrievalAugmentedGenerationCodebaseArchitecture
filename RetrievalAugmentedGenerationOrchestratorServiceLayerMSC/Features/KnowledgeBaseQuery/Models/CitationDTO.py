from uuid import UUID

from Models.DTOs.ApplicationBaseDTO import ApplicationBaseDTO


class CitationDTO(ApplicationBaseDTO):
    """
    Data Transfer Object representing a referenced document chunk citation.
    """

    DocumentId: UUID
    DocumentName: str
    StoragePath: str | None = None
    ChunkIndex: int
    ContentSnippet: str
    RelevanceScore: float
