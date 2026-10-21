from uuid import UUID

from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse

from Exceptions.ValidationException import ValidationException
from Factories.ApplicationRouteFactory import ApplicationRouteFactory
from Features.KnowledgeBaseQuery.Assertion.KnowledgeBaseQueryAssertion import (
    KnowledgeBaseQueryAssertion,
)
from Features.KnowledgeBaseQuery.Models.ConversationDTO import ConversationDTO
from Features.KnowledgeBaseQuery.Models.MessageDTO import MessageDTO
from Features.KnowledgeBaseQuery.Models.QueryRequestDTO import QueryRequestDTO
from Features.KnowledgeBaseQuery.Models.QueryResponseDTO import QueryResponseDTO
from Features.KnowledgeBaseQuery.Services.KnowledgeBaseQueryService import (
    KnowledgeBaseQueryService,
)
from Models.DTOs.APIResponse import APIResponse


class KnowledgeBaseQueryController:
    """
    Controller for the KnowledgeBaseQuery feature.

    Class-based controller per §11 CODING-RULES.md. Exposes:
    - POST /Api/V1/KnowledgeBaseQuery/AskQuestion — Standard RAG question answering with citations.
    - POST /Api/V1/KnowledgeBaseQuery/AskQuestionStream — Real-time token streaming via SSE.
    - GET /Api/V1/KnowledgeBaseQuery/GetConversations — List all conversation sessions.
    - GET /Api/V1/KnowledgeBaseQuery/GetConversationMessages — Retrieve message history for a conversation.
    """

    def __init__(self) -> None:
        self._queryService = KnowledgeBaseQueryService.Current()
        self.Router = APIRouter()

        self.Router.add_api_route(
            ApplicationRouteFactory.KnowledgeBaseQueryRoutes.ASK_QUESTION,
            self.AskQuestionAsynchronous,
            methods=["POST"],
        )
        self.Router.add_api_route(
            ApplicationRouteFactory.KnowledgeBaseQueryRoutes.ASK_QUESTION_STREAM,
            self.AskQuestionStreamAsynchronous,
            methods=["POST"],
        )
        self.Router.add_api_route(
            ApplicationRouteFactory.KnowledgeBaseQueryRoutes.GET_CONVERSATIONS,
            self.GetConversationsAsynchronous,
            methods=["GET"],
        )
        self.Router.add_api_route(
            ApplicationRouteFactory.KnowledgeBaseQueryRoutes.GET_CONVERSATION_MESSAGES,
            self.GetConversationMessagesAsynchronous,
            methods=["GET"],
        )

    async def AskQuestionAsynchronous(
        self,
        request: QueryRequestDTO,
    ) -> APIResponse[QueryResponseDTO]:
        """
        Ask a question over the knowledge base and receive a synthesized answer with citations.
        """
        try:
            KnowledgeBaseQueryAssertion.Current().AssertQueryRequest(request)

            response = await self._queryService.AskQuestionAsynchronous(request)

            return APIResponse[QueryResponseDTO].Succeeded(
                response,
                "Answer generated successfully.",
                200,
            )
        except ValidationException as validationException:
            return APIResponse[QueryResponseDTO].Failed(
                validationException.Message,
                validationException.ValidationErrors,
                400,
            )
        except Exception as ex:
            return APIResponse[QueryResponseDTO].Failed(
                f"An error occurred while answering the question: {ex}",
                [],
                500,
            )

    async def AskQuestionStreamAsynchronous(
        self,
        request: QueryRequestDTO,
    ) -> StreamingResponse:
        """
        Ask a question over the knowledge base and stream answer tokens in real-time via Server-Sent Events.
        """
        KnowledgeBaseQueryAssertion.Current().AssertQueryRequest(request)

        generator = self._queryService.AskQuestionStreamAsynchronous(request)

        return StreamingResponse(
            generator,
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
            },
        )

    async def GetConversationsAsynchronous(self) -> APIResponse[list[ConversationDTO]]:
        """
        Retrieve all conversation sessions ordered by last activity date.
        """
        try:
            conversations = await self._queryService.GetConversationsAsynchronous()
            return APIResponse[list[ConversationDTO]].Succeeded(
                conversations,
                f"Successfully retrieved {len(conversations)} conversation(s).",
                200,
            )
        except Exception as ex:
            return APIResponse[list[ConversationDTO]].Failed(
                f"An error occurred while retrieving conversations: {ex}",
                [],
                500,
            )

    async def GetConversationMessagesAsynchronous(
        self,
        conversationId: UUID = Query(
            ...,
            alias="conversationId",
            description="The unique identifier of the conversation session.",
        ),
    ) -> APIResponse[list[MessageDTO]]:
        """
        Retrieve all message turns and citations for a specific conversation session.
        """
        try:
            KnowledgeBaseQueryAssertion.Current().AssertConversationId(conversationId)

            messages = await self._queryService.GetConversationMessagesAsynchronous(conversationId)

            return APIResponse[list[MessageDTO]].Succeeded(
                messages,
                f"Successfully retrieved {len(messages)} message(s).",
                200,
            )
        except ValidationException as validationException:
            return APIResponse[list[MessageDTO]].Failed(
                validationException.Message,
                validationException.ValidationErrors,
                400,
            )
        except Exception as ex:
            return APIResponse[list[MessageDTO]].Failed(
                f"An error occurred while retrieving messages: {ex}",
                [],
                500,
            )
