from typing import Literal

from Features.DocumentIngestion.Models.IngestedDocumentDTO import IngestedDocumentDTO
from Models.DTOs.ApplicationBaseDTO import ApplicationBaseDTO


class UploadFileResultDTO(ApplicationBaseDTO):
    """
    Streamed (never persisted) terminal result for one file in a batch upload.
    """

    FileIndex: int
    FileName: str
    Status: Literal["Completed", "Duplicate", "Failed"]
    Document: IngestedDocumentDTO | None = None
    ChunksCreated: int = 0
    ErrorMessage: str | None = None
