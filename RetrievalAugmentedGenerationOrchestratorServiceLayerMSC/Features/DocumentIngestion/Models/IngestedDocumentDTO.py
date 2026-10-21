from datetime import datetime
from uuid import UUID

from Models.DTOs.ApplicationBaseDTO import ApplicationBaseDTO


class IngestedDocumentDTO(ApplicationBaseDTO):
    """
    Data Transfer Object representing an ingested document's metadata and state.
    """

    Id: UUID
    FileName: str
    FileExtension: str
    FileSize: int
    MimeType: str
    ContentHash: str
    Status: str
    StoragePath: str | None = None
    ChunkCount: int
    CreatedAt: datetime
