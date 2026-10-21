import json
import re
from collections.abc import AsyncGenerator
from datetime import UTC, datetime
from uuid import UUID, uuid4

from fastapi import HTTPException
import httpx
from sqlalchemy import func, select

from Database.Entities.ChunkEntity import ChunkEntity
from Database.Entities.ConversationEntity import ConversationEntity
from Database.Entities.DocumentEntity import DocumentEntity
from Database.Entities.MessageEntity import MessageEntity
from Features.KnowledgeBaseQuery.Models.CitationDTO import CitationDTO
from Features.KnowledgeBaseQuery.Models.ConversationDTO import ConversationDTO
from Features.KnowledgeBaseQuery.Models.MessageDTO import MessageDTO
from Features.KnowledgeBaseQuery.Models.QueryRequestDTO import QueryRequestDTO
from Features.KnowledgeBaseQuery.Models.QueryResponseDTO import QueryResponseDTO
from Service.DatabaseService import DatabaseService
from Service.SettingsService import SettingsService


class KnowledgeBaseQueryService:
    """
    Service responsible for knowledge base retrieval, reciprocal rank fusion (RRF),
    LLM prompt synthesis via Ollama, conversation management, and real-time streaming.

    Singleton per §8 CODING-RULES.md — use ``KnowledgeBaseQueryService.Current()``.
    """

    _current: "KnowledgeBaseQueryService | None" = None

    def __init__(self) -> None:
        if KnowledgeBaseQueryService._current is not None:
            raise RuntimeError(
                "KnowledgeBaseQueryService is a Singleton; "
                "use KnowledgeBaseQueryService.Current()."
            )
        self._settings = SettingsService.Current()

    @classmethod
    def Current(cls) -> "KnowledgeBaseQueryService":
        if cls._current is None:
            cls._current = cls()
        return cls._current

    async def AskQuestionAsynchronous(
        self,
        request: QueryRequestDTO,
    ) -> QueryResponseDTO:
        """
        Execute hybrid RAG pipeline: retrieve chunks, assemble context, invoke Ollama,
        persist conversation turn, and return answer with citations.
        """
        databaseService = DatabaseService.Current()
        async with databaseService.SessionMaker() as session:
            # 1. Resolve or Create Conversation
            conversationId = request.ConversationId
            if conversationId is not None:
                convResult = await session.execute(
                    select(ConversationEntity).where(ConversationEntity.Id == conversationId)
                )
                conversation = convResult.scalar_one_or_none()
                if conversation is None:
                    raise HTTPException(
                        status_code=404,
                        detail=f"Conversation with ID '{conversationId}' not found.",
                    )
            else:
                title = request.Question[:80].strip()
                conversation = ConversationEntity(
                    Id=uuid4(),
                    Title=title,
                )
                session.add(conversation)
                await session.commit()
                conversationId = conversation.Id

            # 2. Load Prior Messages for Multi-Turn Context
            historyResult = await session.execute(
                select(MessageEntity)
                .where(MessageEntity.ConversationId == conversationId)
                .order_by(MessageEntity.CreatedAt.asc())
            )
            priorMessages = historyResult.scalars().all()

        # 3. Hybrid Retrieval (Dense Vector + Sparse FTS with RRF)
        retrievedChunks = await self._RetrieveChunksHybridAsynchronous(
            question=request.Question,
            topK=request.TopK,
        )

        citations: list[CitationDTO] = [
            CitationDTO(
                DocumentId=doc.Id,
                DocumentName=doc.FileName,
                StoragePath=doc.StoragePath,
                ChunkIndex=chunk.ChunkIndex,
                ContentSnippet=chunk.Content[:300].strip(),
                RelevanceScore=round(score, 4),
            )
            for chunk, doc, score in retrievedChunks
        ]

        # 4. Construct Prompt
        systemPrompt = self._BuildSystemPrompt()
        userPrompt = self._BuildUserPrompt(
            question=request.Question,
            retrievedChunks=retrievedChunks,
            priorMessages=priorMessages,
        )

        # 5. Call Ollama for Synthesis
        answer = await self._GenerateAnswerAsynchronous(systemPrompt, userPrompt)

        # 6. Persist User Question and Assistant Answer in RK_MessagesTBL
        citationsJson = json.dumps([citation.model_dump(mode="json") for citation in citations])
        userMessage = MessageEntity(
            Id=uuid4(),
            ConversationId=conversationId,
            Role="User",
            Content=request.Question,
            CitationsJson=None,
        )
        assistantMessage = MessageEntity(
            Id=uuid4(),
            ConversationId=conversationId,
            Role="Assistant",
            Content=answer,
            CitationsJson=citationsJson,
        )

        async with databaseService.SessionMaker() as session:
            session.add(userMessage)
            session.add(assistantMessage)
            await session.commit()

        return QueryResponseDTO(
            ConversationId=conversationId,
            Question=request.Question,
            Answer=answer,
            Citations=citations,
            CreatedAt=datetime.now(UTC),
        )

    async def AskQuestionStreamAsynchronous(
        self,
        request: QueryRequestDTO,
    ) -> AsyncGenerator[str, None]:
        """
        Execute hybrid RAG pipeline and stream generated answer tokens in real-time
        using Server-Sent Events (SSE).
        """
        databaseService = DatabaseService.Current()
        async with databaseService.SessionMaker() as session:
            # 1. Resolve or Create Conversation
            conversationId = request.ConversationId
            if conversationId is not None:
                convResult = await session.execute(
                    select(ConversationEntity).where(ConversationEntity.Id == conversationId)
                )
                conversation = convResult.scalar_one_or_none()
                if conversation is None:
                    yield f"event: error\ndata: {json.dumps({'error': f'Conversation {conversationId} not found.'})}\n\n"
                    return
            else:
                title = request.Question[:80].strip()
                conversation = ConversationEntity(
                    Id=uuid4(),
                    Title=title,
                )
                session.add(conversation)
                await session.commit()
                conversationId = conversation.Id

            historyResult = await session.execute(
                select(MessageEntity)
                .where(MessageEntity.ConversationId == conversationId)
                .order_by(MessageEntity.CreatedAt.asc())
            )
            priorMessages = historyResult.scalars().all()

        # 2. Hybrid Retrieval
        retrievedChunks = await self._RetrieveChunksHybridAsynchronous(
            question=request.Question,
            topK=request.TopK,
        )

        citations: list[CitationDTO] = [
            CitationDTO(
                DocumentId=doc.Id,
                DocumentName=doc.FileName,
                StoragePath=doc.StoragePath,
                ChunkIndex=chunk.ChunkIndex,
                ContentSnippet=chunk.Content[:300].strip(),
                RelevanceScore=round(score, 4),
            )
            for chunk, doc, score in retrievedChunks
        ]

        # Send initial metadata event with ConversationId and Citations
        initPayload = {
            "ConversationId": str(conversationId),
            "Citations": [citation.model_dump(mode="json") for citation in citations],
        }
        yield f"event: metadata\ndata: {json.dumps(initPayload)}\n\n"

        # 3. Construct Prompts
        systemPrompt = self._BuildSystemPrompt()
        userPrompt = self._BuildUserPrompt(
            question=request.Question,
            retrievedChunks=retrievedChunks,
            priorMessages=priorMessages,
        )

        # 4. Stream Tokens from Ollama
        fullAnswerParts: list[str] = []
        async with httpx.AsyncClient(timeout=180.0) as client:
            async with client.stream(
                "POST",
                f"{self._settings.OLLAMA_BASE_URL}/api/chat",
                json={
                    "model": self._settings.GENERATION_MODEL,
                    "messages": [
                        {"role": "system", "content": systemPrompt},
                        {"role": "user", "content": userPrompt},
                    ],
                    "stream": True,
                    "options": {"num_ctx": 4096},
                },
            ) as response:
                if response.status_code != 200:
                    yield f"event: error\ndata: {json.dumps({'error': f'Ollama error {response.status_code}'})}\n\n"
                    return

                async for line in response.aiter_lines():
                    if not line:
                        continue
                    try:
                        chunkData = json.loads(line)
                        token = chunkData.get("message", {}).get("content", "")
                        if token:
                            fullAnswerParts.append(token)
                            yield f"data: {json.dumps({'Token': token})}\n\n"
                    except json.JSONDecodeError:
                        continue

        # 5. Persist Conversation Turns
        fullAnswer = "".join(fullAnswerParts)
        citationsJson = json.dumps([citation.model_dump(mode="json") for citation in citations])

        userMessage = MessageEntity(
            Id=uuid4(),
            ConversationId=conversationId,
            Role="User",
            Content=request.Question,
            CitationsJson=None,
        )
        assistantMessage = MessageEntity(
            Id=uuid4(),
            ConversationId=conversationId,
            Role="Assistant",
            Content=fullAnswer,
            CitationsJson=citationsJson,
        )

        async with databaseService.SessionMaker() as session:
            session.add(userMessage)
            session.add(assistantMessage)
            await session.commit()

        yield "data: [DONE]\n\n"

    async def GetConversationsAsynchronous(self) -> list[ConversationDTO]:
        """Retrieve all conversations ordered by last update date."""
        databaseService = DatabaseService.Current()
        async with databaseService.SessionMaker() as session:
            result = await session.execute(
                select(ConversationEntity).order_by(ConversationEntity.UpdatedAt.desc())
            )
            conversations = result.scalars().all()
            return [
                ConversationDTO(
                    Id=conv.Id,
                    Title=conv.Title,
                    CreatedAt=conv.CreatedAt,
                    UpdatedAt=conv.UpdatedAt,
                )
                for conv in conversations
            ]

    async def GetConversationMessagesAsynchronous(
        self,
        conversationId: UUID,
    ) -> list[MessageDTO]:
        """Retrieve all messages for a specific conversation ordered chronologically."""
        databaseService = DatabaseService.Current()
        async with databaseService.SessionMaker() as session:
            result = await session.execute(
                select(MessageEntity)
                .where(MessageEntity.ConversationId == conversationId)
                .order_by(MessageEntity.CreatedAt.asc())
            )
            messages = result.scalars().all()
            messageDtos: list[MessageDTO] = []
            for msg in messages:
                citations: list[CitationDTO] = []
                if msg.CitationsJson:
                    try:
                        rawList = json.loads(msg.CitationsJson)
                        citations = [CitationDTO(**item) for item in rawList]
                    except Exception:
                        citations = []
                messageDtos.append(
                    MessageDTO(
                        Id=msg.Id,
                        ConversationId=msg.ConversationId,
                        Role=msg.Role,
                        Content=msg.Content,
                        Citations=citations,
                        CreatedAt=msg.CreatedAt,
                    )
                )
            return messageDtos

    async def _RetrieveChunksHybridAsynchronous(
        self,
        question: str,
        topK: int,
    ) -> list[tuple[ChunkEntity, DocumentEntity, float]]:
        """
        Execute dense vector search and sparse full-text search, merging them
        via Reciprocal Rank Fusion (RRF with k=60).
        """
        databaseService = DatabaseService.Current()

        # 1. Generate Query Vector Embedding via Ollama
        queryVector = await self._GenerateQueryEmbeddingAsynchronous(question)

        denseRanked: list[tuple[ChunkEntity, DocumentEntity]] = []
        sparseRanked: list[tuple[ChunkEntity, DocumentEntity]] = []

        async with databaseService.SessionMaker() as session:
            # 2. Dense Vector Search (pgvector cosine distance)
            denseStmt = (
                select(ChunkEntity, DocumentEntity)
                .join(DocumentEntity, ChunkEntity.DocumentId == DocumentEntity.Id)
                .order_by(ChunkEntity.Embedding.cosine_distance(queryVector))
                .limit(topK * 2)
            )
            denseResult = await session.execute(denseStmt)
            denseRanked = list(denseResult.all())

            # 3. Sparse Full-Text Search (PostgreSQL websearch_to_tsquery)
            cleanTerms = re.sub(r"[^\w\s]", " ", question).strip()
            if cleanTerms:
                try:
                    tsQuery = func.websearch_to_tsquery("english", cleanTerms)
                    sparseStmt = (
                        select(ChunkEntity, DocumentEntity)
                        .join(DocumentEntity, ChunkEntity.DocumentId == DocumentEntity.Id)
                        .where(func.to_tsvector("english", ChunkEntity.Content).op("@@")(tsQuery))
                        .order_by(
                            func.ts_rank_cd(
                                func.to_tsvector("english", ChunkEntity.Content), tsQuery
                            ).desc()
                        )
                        .limit(topK * 2)
                    )
                    sparseResult = await session.execute(sparseStmt)
                    sparseRanked = list(sparseResult.all())
                except Exception:
                    sparseRanked = []

        # 4. Reciprocal Rank Fusion (RRF with k=60)
        k = 60.0
        scores: dict[UUID, float] = {}
        chunkMap: dict[UUID, tuple[ChunkEntity, DocumentEntity]] = {}

        for rank, (chunk, doc) in enumerate(denseRanked, start=1):
            scores[chunk.Id] = scores.get(chunk.Id, 0.0) + (1.0 / (k + rank))
            chunkMap[chunk.Id] = (chunk, doc)

        for rank, (chunk, doc) in enumerate(sparseRanked, start=1):
            scores[chunk.Id] = scores.get(chunk.Id, 0.0) + (1.0 / (k + rank))
            chunkMap[chunk.Id] = (chunk, doc)

        # Sort by merged RRF score descending
        sortedItems = sorted(scores.items(), key=lambda item: item[1], reverse=True)
        topItems = sortedItems[:topK]

        return [
            (chunkMap[chunkId][0], chunkMap[chunkId][1], score)
            for chunkId, score in topItems
        ]

    async def _GenerateQueryEmbeddingAsynchronous(self, text: str) -> list[float]:
        """Generate embedding for query string using Ollama bge-m3."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{self._settings.OLLAMA_BASE_URL}/api/embeddings",
                json={
                    "model": self._settings.EMBEDDING_MODEL,
                    "prompt": text,
                },
            )
            if response.status_code != 200:
                raise RuntimeError(
                    f"Ollama embedding failed with HTTP {response.status_code}: {response.text}"
                )
            data = response.json()
            return data.get("embedding", [])

    async def _GenerateAnswerAsynchronous(
        self,
        systemPrompt: str,
        userPrompt: str,
    ) -> str:
        """Invoke Ollama chat completion synchronously."""
        async with httpx.AsyncClient(timeout=180.0) as client:
            response = await client.post(
                f"{self._settings.OLLAMA_BASE_URL}/api/chat",
                json={
                    "model": self._settings.GENERATION_MODEL,
                    "messages": [
                        {"role": "system", "content": systemPrompt},
                        {"role": "user", "content": userPrompt},
                    ],
                    "stream": False,
                    "options": {"num_ctx": 4096},
                },
            )
            if response.status_code != 200:
                raise RuntimeError(
                    f"Ollama chat generation failed with HTTP {response.status_code}: {response.text}"
                )
            data = response.json()
            return data.get("message", {}).get("content", "").strip()

    def _BuildSystemPrompt(self) -> str:
        return (
            "You are RetreviaKentro, an intelligent enterprise knowledge assistant answering questions "
            "over company documentation and ingested knowledge base files.\n\n"
            "Guidelines:\n"
            "1. Ground your answer primarily on the provided context excerpts from the knowledge base.\n"
            "2. Whenever citing facts, reference the source document (e.g. '[Source: RemoteWorkPolicy.md]').\n"
            "3. If the provided context is insufficient or does not contain the answer, provide helpful general "
            "knowledge or best practices, but you MUST include an explicit disclaimer stating that this information "
            "was not found in the ingested knowledge base documents.\n"
            "4. Be professional, clear, structured, and helpful."
        )

    def _BuildUserPrompt(
        self,
        question: str,
        retrievedChunks: list[tuple[ChunkEntity, DocumentEntity, float]],
        priorMessages: list[MessageEntity],
    ) -> str:
        parts: list[str] = []

        # Context Section
        if retrievedChunks:
            parts.append("### Context Excerpts from Knowledge Base:")
            for index, (chunk, doc, score) in enumerate(retrievedChunks, start=1):
                pathNote = f" (Path: {doc.StoragePath})" if doc.StoragePath else ""
                sanitizedContent = re.sub(
                    r"data:image\/[^;]+;base64,[A-Za-z0-9+\/=]+",
                    "[Embedded Image Data]",
                    chunk.Content,
                )
                trimmedContent = sanitizedContent[:1000].strip()
                parts.append(
                    f"--- Source {index}: {doc.FileName}{pathNote} [Relevance: {score:.4f}] ---\n"
                    f"{trimmedContent}"
                )
        else:
            parts.append("### Context Excerpts from Knowledge Base:\n[No matching documents found]")

        # Multi-turn History Section (last 6 turns)
        if priorMessages:
            parts.append("\n### Conversation History:")
            for msg in priorMessages[-6:]:
                parts.append(f"{msg.Role}: {msg.Content.strip()}")

        # Current Question
        parts.append(f"\n### Current User Question:\n{question}")
        return "\n\n".join(parts)
