from datetime import datetime
from uuid import UUID

from Models.DTOs.ApplicationBaseDTO import ApplicationBaseDTO


class ConversationDTO(ApplicationBaseDTO):
    """
    Data Transfer Object representing a conversation session.
    """

    Id: UUID
    Title: str
    CreatedAt: datetime
    UpdatedAt: datetime
