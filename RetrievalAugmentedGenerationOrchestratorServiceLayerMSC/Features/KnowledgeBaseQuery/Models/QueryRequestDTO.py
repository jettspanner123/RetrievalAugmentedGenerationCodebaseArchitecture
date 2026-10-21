from uuid import UUID

from pydantic import Field, field_validator

from Models.DTOs.ApplicationBaseDTO import ApplicationBaseDTO


class QueryRequestDTO(ApplicationBaseDTO):
    """
    Request DTO for querying the knowledge base with a question.
    """

    Question: str = Field(
        ...,
        min_length=1,
        max_length=4000,
        description="The natural language question to ask over the knowledge base.",
    )
    ConversationId: UUID | None = Field(
        default=None,
        description="Optional conversation ID to continue an existing multi-turn chat session.",
    )
    TopK: int = Field(
        default=10,
        ge=1,
        le=20,
        description="Number of top relevant chunks to retrieve and inject into the prompt context.",
    )

    @field_validator("Question")
    @classmethod
    def ValidateQuestion(cls, value: str) -> str:
        trimmed = value.strip()
        if not trimmed:
            raise ValueError("Question cannot be empty or whitespace.")
        return trimmed
