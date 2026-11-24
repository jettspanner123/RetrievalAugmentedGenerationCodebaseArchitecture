from typing import Literal

from Models.DTOs.ApplicationBaseDTO import ApplicationBaseDTO

UploadStageLiteral = Literal["Queued", "Uploading", "Parsing", "Chunking", "Embedding", "Saving"]


class UploadProgressEventDTO(ApplicationBaseDTO):
    """
    Streamed (never persisted) event reporting one file's current ingestion
    stage within a batch upload. See
    specs/002-knowledge-base-manager/data-model.md.
    """

    FileIndex: int
    FileName: str
    Stage: UploadStageLiteral
    CurrentChunk: int | None = None
    TotalChunks: int | None = None
