from datetime import datetime
from uuid import UUID

from Features.KnowledgeBaseQuery.Models.CitationDTO import CitationDTO
from Models.DTOs.ApplicationBaseDTO import ApplicationBaseDTO


class QueryResponseDTO(ApplicationBaseDTO):
    """
    Response DTO containing the synthesized answer, citations, and conversation metadata.
    """

    ConversationId: UUID
    Question: str
    Answer: str
    Citations: list[CitationDTO] = []
    CreatedAt: datetime
