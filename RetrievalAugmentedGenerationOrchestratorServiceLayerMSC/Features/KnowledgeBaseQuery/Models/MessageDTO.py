from datetime import datetime
from uuid import UUID

from Features.KnowledgeBaseQuery.Models.CitationDTO import CitationDTO
from Models.DTOs.ApplicationBaseDTO import ApplicationBaseDTO


class MessageDTO(ApplicationBaseDTO):
    """
    Data Transfer Object representing a single message turn in a conversation.
    """

    Id: UUID
    ConversationId: UUID
    Role: str
    Content: str
    Citations: list[CitationDTO] = []
    CreatedAt: datetime
