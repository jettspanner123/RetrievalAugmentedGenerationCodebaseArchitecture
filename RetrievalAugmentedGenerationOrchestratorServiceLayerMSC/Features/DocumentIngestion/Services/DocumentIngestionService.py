import contextlib
import hashlib
import os
import random
import string
from collections.abc import AsyncGenerator
from datetime import datetime
from uuid import uuid4

import httpx
from fastapi import UploadFile
from sqlalchemy import select

from Database.Entities.ChunkEntity import ChunkEntity
from Database.Entities.DocumentEntity import DocumentEntity
from Exceptions.ValidationException import ValidationException
from Features.DocumentIngestion.Assertion.DocumentIngestionAssertion import (
    DocumentIngestionAssertion,
)
from Features.DocumentIngestion.Models.BatchUploadSummaryDTO import BatchUploadSummaryDTO
from Features.DocumentIngestion.Models.DocumentUploadResponseDTO import DocumentUploadResponseDTO
from Features.DocumentIngestion.Models.IngestedDocumentDTO import IngestedDocumentDTO
from Features.DocumentIngestion.Models.UploadFileResultDTO import UploadFileResultDTO
from Features.DocumentIngestion.Models.UploadProgressEventDTO import (
    UploadProgressEventDTO,
    UploadStageLiteral,
)
from Features.DocumentIngestion.Utilities.DocumentParserUtility import DocumentParserUtility
from Features.DocumentIngestion.Utilities.TextChunkerUtility import TextChunkerUtility
from Service.DatabaseService import DatabaseService
from Service.SettingsService import SettingsService


class DocumentIngestionService:
    """
    Orchestrates document ingestion: parsing, chunking, embedding generation,
    and storage into PostgreSQL with pgvector.

    Singleton per §8 CODING-RULES.md — use ``DocumentIngestionService.Current()``.
    """

    _current: "DocumentIngestionService | None" = None

    def __init__(self) -> None:
        if DocumentIngestionService._current is not None:
            raise RuntimeError(
                "DocumentIngestionService is a Singleton; use DocumentIngestionService.Current()."
            )
        self._settings = SettingsService.Current()
        self._parser = DocumentParserUtility.Current()
        self._chunker = TextChunkerUtility.Current()

    @classmethod
    def Current(cls) -> "DocumentIngestionService":
        if cls._current is None:
            cls._current = cls()
        return cls._current

    async def UploadDocumentAsynchronous(
        self,
        file: UploadFile,
    ) -> DocumentUploadResponseDTO:
        """
        Ingest, validate, store on disk, parse, chunk, embed, and index an uploaded document.
        """
        fileName = file.filename or "unknown"
        fileBytes = await file.read()
        DocumentIngestionAssertion.Current().AssertFileBytes(fileBytes)

        fileSize = len(fileBytes)
        mimeType = file.content_type or "application/octet-stream"

        # 1. Compute Content Hash
        contentHash = hashlib.sha256(fileBytes).hexdigest()
        baseName, extension = os.path.splitext(fileName)
        cleanExtension = extension.lower()

        databaseService = DatabaseService.Current()

        # 2. Duplicate Detection
        async with databaseService.SessionMaker() as session:
            existingResult = await session.execute(
                select(DocumentEntity).where(DocumentEntity.ContentHash == contentHash)
            )
            existingDoc = existingResult.scalar_one_or_none()

            if existingDoc is not None:
                docDto = IngestedDocumentDTO(
                    Id=existingDoc.Id,
                    FileName=existingDoc.FileName,
                    FileExtension=existingDoc.FileExtension,
                    FileSize=existingDoc.FileSize,
                    MimeType=existingDoc.MimeType,
                    ContentHash=existingDoc.ContentHash,
                    Status=existingDoc.Status,
                    StoragePath=existingDoc.StoragePath,
                    ChunkCount=existingDoc.ChunkCount,
                    CreatedAt=existingDoc.CreatedAt,
                )
                return DocumentUploadResponseDTO(
                    Document=docDto,
                    ChunksCreated=0,
                    IsDuplicate=True,
                    Message=f"Document '{fileName}' already exists in the knowledge base.",
                )

        # 3. Generate Stored File Name and Save to Local Disk Storage
        # Format: <BaseName>_<ShortUUID(4 capital letters)>_<Date(e.g. 21Oct2026)><Extension>
        shortCode = "".join(random.choices(string.ascii_uppercase, k=4))
        dateString = datetime.now().strftime("%d%b%Y")
        storedFileName = f"{baseName}_{shortCode}_{dateString}{extension}"

        storageDirectory = self._settings.DOCUMENT_STORAGE_PATH
        os.makedirs(storageDirectory, exist_ok=True)

        fullStoragePath = os.path.join(storageDirectory, storedFileName)
        relativeStoragePath = f"{storageDirectory.rstrip('/')}/{storedFileName}".replace("\\", "/")

        with open(fullStoragePath, "wb") as diskFile:
            diskFile.write(fileBytes)

        try:
            # 4. Parse Document Content
            rawContent = await self._parser.ParseDocumentAsynchronous(
                fileBytes, fileName, cleanExtension
            )

            cleanContent = rawContent.strip()
            if not cleanContent:
                raise ValidationException("No readable text could be extracted from the document.")

            # 5. Chunk Document
            chunkTexts = self._chunker.ChunkText(cleanContent, chunkSize=800, chunkOverlap=150)
            if not chunkTexts:
                raise ValidationException("Document text could not be chunked.")

            # 6. Generate Embeddings for Chunks via Ollama
            chunkEmbeddings = await self._GenerateEmbeddingsAsynchronous(chunkTexts)

            # 7. Persist Document & Chunks in a Single Transaction
            newDocId = uuid4()
            docEntity = DocumentEntity(
                Id=newDocId,
                FileName=fileName,
                FileExtension=cleanExtension,
                FileSize=fileSize,
                MimeType=mimeType,
                ContentHash=contentHash,
                Status="Completed",
                StoragePath=relativeStoragePath,
                ChunkCount=len(chunkTexts),
                RawContent=cleanContent,
                MetadataJson=None,
            )

            chunkEntities: list[ChunkEntity] = []
            for index, (chunkText, embedding) in enumerate(
                zip(chunkTexts, chunkEmbeddings, strict=True)
            ):
                tokenCount = max(1, len(chunkText) // 4)
                chunkEntities.append(
                    ChunkEntity(
                        Id=uuid4(),
                        DocumentId=newDocId,
                        ChunkIndex=index,
                        Content=chunkText,
                        TokenCount=tokenCount,
                        Embedding=embedding,
                    )
                )

            async with databaseService.SessionMaker() as session:
                session.add(docEntity)
                session.add_all(chunkEntities)
                await session.commit()
                await session.refresh(docEntity)

        except Exception:
            # Cleanup on failure to prevent orphaned files
            if os.path.exists(fullStoragePath):
                try:
                    os.remove(fullStoragePath)
                except Exception:
                    pass
            raise

        docDto = IngestedDocumentDTO(
            Id=docEntity.Id,
            FileName=docEntity.FileName,
            FileExtension=docEntity.FileExtension,
            FileSize=docEntity.FileSize,
            MimeType=docEntity.MimeType,
            ContentHash=docEntity.ContentHash,
            Status=docEntity.Status,
            StoragePath=docEntity.StoragePath,
            ChunkCount=docEntity.ChunkCount,
            CreatedAt=docEntity.CreatedAt,
        )

        return DocumentUploadResponseDTO(
            Document=docDto,
            ChunksCreated=len(chunkEntities),
            IsDuplicate=False,
            Message=(
                f"Document '{fileName}' successfully ingested and indexed "
                f"({len(chunkEntities)} chunks created)."
            ),
        )

    async def GetDocumentsAsynchronous(self) -> list[IngestedDocumentDTO]:
        """Retrieve all ingested documents ordered by creation date."""
        databaseService = DatabaseService.Current()
        async with databaseService.SessionMaker() as session:
            result = await session.execute(
                select(DocumentEntity).order_by(DocumentEntity.CreatedAt.desc())
            )
            entities = result.scalars().all()

            return [
                IngestedDocumentDTO(
                    Id=doc.Id,
                    FileName=doc.FileName,
                    FileExtension=doc.FileExtension,
                    FileSize=doc.FileSize,
                    MimeType=doc.MimeType,
                    ContentHash=doc.ContentHash,
                    Status=doc.Status,
                    StoragePath=doc.StoragePath,
                    ChunkCount=doc.ChunkCount,
                    CreatedAt=doc.CreatedAt,
                )
                for doc in entities
            ]

    async def UploadDocumentsBatchStreamAsynchronous(
        self,
        files: list[UploadFile],
    ) -> AsyncGenerator[str, None]:
        """
        Ingest a batch of files one at a time (sequential, not concurrent -
        see research.md §2), streaming an SSE progress event per stage change
        and one result event per finished file, ending with a batch summary.

        Reuses the same per-file pipeline, duplicate-detection order, and
        cleanup-on-failure behavior as ``UploadDocumentAsynchronous`` above
        (deliberately left untouched - see research.md §3) without modifying
        it: the embedding loop here is its own copy so it can `yield`
        progress between chunks, which the existing coroutine's loop cannot.

        See specs/002-knowledge-base-manager/contracts/document-ingestion-batch-stream-api.md
        for the exact event contract this method implements.
        """
        databaseService = DatabaseService.Current()
        succeededCount = 0
        duplicateCount = 0
        failedCount = 0

        for fileIndex, file in enumerate(files):
            fileName = file.filename or "unknown"

            try:
                DocumentIngestionAssertion.Current().AssertUploadFile(file)
            except ValidationException as validationException:
                failedCount += 1
                yield self._FormatFileResultFrame(
                    UploadFileResultDTO(
                        FileIndex=fileIndex,
                        FileName=fileName,
                        Status="Failed",
                        ErrorMessage=validationException.Message,
                    )
                )
                continue

            yield self._FormatProgressEventFrame(fileIndex, fileName, "Uploading")
            fileBytes = await file.read()

            try:
                DocumentIngestionAssertion.Current().AssertFileBytes(fileBytes)
            except ValidationException as validationException:
                failedCount += 1
                yield self._FormatFileResultFrame(
                    UploadFileResultDTO(
                        FileIndex=fileIndex,
                        FileName=fileName,
                        Status="Failed",
                        ErrorMessage=validationException.Message,
                    )
                )
                continue

            fileSize = len(fileBytes)
            mimeType = file.content_type or "application/octet-stream"
            contentHash = hashlib.sha256(fileBytes).hexdigest()
            baseName, extension = os.path.splitext(fileName)
            cleanExtension = extension.lower()

            async with databaseService.SessionMaker() as session:
                existingResult = await session.execute(
                    select(DocumentEntity).where(DocumentEntity.ContentHash == contentHash)
                )
                existingDoc = existingResult.scalar_one_or_none()

            if existingDoc is not None:
                duplicateCount += 1
                yield self._FormatFileResultFrame(
                    UploadFileResultDTO(
                        FileIndex=fileIndex,
                        FileName=fileName,
                        Status="Duplicate",
                        Document=IngestedDocumentDTO(
                            Id=existingDoc.Id,
                            FileName=existingDoc.FileName,
                            FileExtension=existingDoc.FileExtension,
                            FileSize=existingDoc.FileSize,
                            MimeType=existingDoc.MimeType,
                            ContentHash=existingDoc.ContentHash,
                            Status=existingDoc.Status,
                            StoragePath=existingDoc.StoragePath,
                            ChunkCount=existingDoc.ChunkCount,
                            CreatedAt=existingDoc.CreatedAt,
                        ),
                    )
                )
                continue

            shortCode = "".join(random.choices(string.ascii_uppercase, k=4))
            dateString = datetime.now().strftime("%d%b%Y")
            storedFileName = f"{baseName}_{shortCode}_{dateString}{extension}"

            storageDirectory = self._settings.DOCUMENT_STORAGE_PATH
            os.makedirs(storageDirectory, exist_ok=True)

            fullStoragePath = os.path.join(storageDirectory, storedFileName)
            relativeStoragePath = (
                f"{storageDirectory.rstrip('/')}/{storedFileName}".replace("\\", "/")
            )

            with open(fullStoragePath, "wb") as diskFile:
                diskFile.write(fileBytes)

            try:
                yield self._FormatProgressEventFrame(fileIndex, fileName, "Parsing")
                rawContent = await self._parser.ParseDocumentAsynchronous(
                    fileBytes, fileName, cleanExtension
                )
                cleanContent = rawContent.strip()
                if not cleanContent:
                    raise ValidationException(
                        "No readable text could be extracted from the document."
                    )

                yield self._FormatProgressEventFrame(fileIndex, fileName, "Chunking")
                chunkTexts = self._chunker.ChunkText(cleanContent, chunkSize=800, chunkOverlap=150)
                if not chunkTexts:
                    raise ValidationException("Document text could not be chunked.")

                totalChunks = len(chunkTexts)
                chunkEmbeddings: list[list[float]] = []
                async with httpx.AsyncClient(timeout=60.0) as client:
                    for chunkPosition, chunkText in enumerate(chunkTexts, start=1):
                        yield self._FormatProgressEventFrame(
                            fileIndex, fileName, "Embedding", chunkPosition, totalChunks
                        )
                        response = await client.post(
                            f"{self._settings.OLLAMA_BASE_URL}/api/embeddings",
                            json={"model": self._settings.EMBEDDING_MODEL, "prompt": chunkText},
                        )
                        if response.status_code != 200:
                            raise RuntimeError(
                                f"Ollama embedding failed with HTTP {response.status_code}: "
                                f"{response.text}"
                            )
                        chunkEmbeddings.append(response.json().get("embedding", []))

                yield self._FormatProgressEventFrame(fileIndex, fileName, "Saving")
                newDocId = uuid4()
                docEntity = DocumentEntity(
                    Id=newDocId,
                    FileName=fileName,
                    FileExtension=cleanExtension,
                    FileSize=fileSize,
                    MimeType=mimeType,
                    ContentHash=contentHash,
                    Status="Completed",
                    StoragePath=relativeStoragePath,
                    ChunkCount=totalChunks,
                    RawContent=cleanContent,
                    MetadataJson=None,
                )
                chunkEntities: list[ChunkEntity] = [
                    ChunkEntity(
                        Id=uuid4(),
                        DocumentId=newDocId,
                        ChunkIndex=index,
                        Content=chunkText,
                        TokenCount=max(1, len(chunkText) // 4),
                        Embedding=embedding,
                    )
                    for index, (chunkText, embedding) in enumerate(
                        zip(chunkTexts, chunkEmbeddings, strict=True)
                    )
                ]

                async with databaseService.SessionMaker() as session:
                    session.add(docEntity)
                    session.add_all(chunkEntities)
                    await session.commit()
                    await session.refresh(docEntity)

            except Exception as ex:
                if os.path.exists(fullStoragePath):
                    with contextlib.suppress(Exception):
                        os.remove(fullStoragePath)
                failedCount += 1
                errorMessage = ex.Message if isinstance(ex, ValidationException) else str(ex)
                yield self._FormatFileResultFrame(
                    UploadFileResultDTO(
                        FileIndex=fileIndex,
                        FileName=fileName,
                        Status="Failed",
                        ErrorMessage=errorMessage,
                    )
                )
                continue

            succeededCount += 1
            yield self._FormatFileResultFrame(
                UploadFileResultDTO(
                    FileIndex=fileIndex,
                    FileName=fileName,
                    Status="Completed",
                    ChunksCreated=len(chunkEntities),
                    Document=IngestedDocumentDTO(
                        Id=docEntity.Id,
                        FileName=docEntity.FileName,
                        FileExtension=docEntity.FileExtension,
                        FileSize=docEntity.FileSize,
                        MimeType=docEntity.MimeType,
                        ContentHash=docEntity.ContentHash,
                        Status=docEntity.Status,
                        StoragePath=docEntity.StoragePath,
                        ChunkCount=docEntity.ChunkCount,
                        CreatedAt=docEntity.CreatedAt,
                    ),
                )
            )

        summary = BatchUploadSummaryDTO(
            TotalFiles=len(files),
            SucceededCount=succeededCount,
            DuplicateCount=duplicateCount,
            FailedCount=failedCount,
        )
        yield f"event: batchComplete\ndata: {summary.model_dump_json()}\n\n"
        yield "data: [DONE]\n\n"

    def _FormatProgressEventFrame(
        self,
        fileIndex: int,
        fileName: str,
        stage: UploadStageLiteral,
        currentChunk: int | None = None,
        totalChunks: int | None = None,
    ) -> str:
        event = UploadProgressEventDTO(
            FileIndex=fileIndex,
            FileName=fileName,
            Stage=stage,
            CurrentChunk=currentChunk,
            TotalChunks=totalChunks,
        )
        return f"event: progress\ndata: {event.model_dump_json()}\n\n"

    def _FormatFileResultFrame(self, result: UploadFileResultDTO) -> str:
        return f"event: fileComplete\ndata: {result.model_dump_json()}\n\n"

    async def _GenerateEmbeddingsAsynchronous(self, chunkTexts: list[str]) -> list[list[float]]:
        """Call Ollama embeddings API for each chunk."""
        embeddings: list[list[float]] = []

        async with httpx.AsyncClient(timeout=60.0) as client:
            for text in chunkTexts:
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
                embeddings.append(data.get("embedding", []))

        return embeddings
