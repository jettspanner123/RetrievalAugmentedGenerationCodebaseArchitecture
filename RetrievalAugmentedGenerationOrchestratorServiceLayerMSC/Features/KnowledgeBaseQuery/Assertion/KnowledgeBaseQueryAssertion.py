from uuid import UUID

from Exceptions.ValidationException import ValidationException
from Features.KnowledgeBaseQuery.Models.QueryRequestDTO import QueryRequestDTO


class KnowledgeBaseQueryAssertion:
    """
    Assertion guard for the KnowledgeBaseQuery feature.

    Validates QueryRequestDTO contracts and conversation query parameters.
    Mirrors §10 CODING-RULES.md — use ``KnowledgeBaseQueryAssertion.Current()``.
    """

    _current: "KnowledgeBaseQueryAssertion | None" = None

    def __init__(self) -> None:
        if KnowledgeBaseQueryAssertion._current is not None:
            raise RuntimeError(
                "KnowledgeBaseQueryAssertion is a Singleton; "
                "use KnowledgeBaseQueryAssertion.Current()."
            )

    @classmethod
    def Current(cls) -> "KnowledgeBaseQueryAssertion":
        if cls._current is None:
            cls._current = cls()
        return cls._current

    def AssertQueryRequest(self, request: QueryRequestDTO | None) -> None:
        """
        Assert that the query request is non-null, has a non-empty question,
        and requests a valid number of chunks.
        """
        if request is None:
            raise ValidationException(["Query request body cannot be empty."])

        if not request.Question or not request.Question.strip():
            raise ValidationException(["A question must be provided."])

        if len(request.Question.strip()) > 4000:
            raise ValidationException(["Question exceeds maximum length of 4000 characters."])

        if request.TopK < 1 or request.TopK > 20:
            raise ValidationException(["TopK must be between 1 and 20."])

    def AssertConversationId(self, conversationId: UUID | None) -> None:
        """
        Assert that a valid conversation ID is provided.
        """
        if conversationId is None:
            raise ValidationException(["Conversation ID must be provided."])
