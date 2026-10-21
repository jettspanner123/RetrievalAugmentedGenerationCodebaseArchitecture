from Features.DocumentIngestion.Models.IngestedDocumentDTO import IngestedDocumentDTO
from Models.DTOs.ApplicationBaseDTO import ApplicationBaseDTO


class DocumentUploadResponseDTO(ApplicationBaseDTO):
    """
    Data Transfer Object returned after uploading and processing a document.
    """

    Document: IngestedDocumentDTO
    ChunksCreated: int
    IsDuplicate: bool = False
    Message: str = "Document successfully processed and indexed."
