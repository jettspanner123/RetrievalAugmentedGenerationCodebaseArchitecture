from fastapi import APIRouter, File, UploadFile

from Exceptions.ValidationException import ValidationException
from Factories.ApplicationRouteFactory import ApplicationRouteFactory
from Features.DocumentIngestion.Assertion.DocumentIngestionAssertion import (
    DocumentIngestionAssertion,
)
from Features.DocumentIngestion.Models.DocumentUploadResponseDTO import DocumentUploadResponseDTO
from Features.DocumentIngestion.Models.IngestedDocumentDTO import IngestedDocumentDTO
from Features.DocumentIngestion.Services.DocumentIngestionService import DocumentIngestionService
from Models.DTOs.APIResponse import APIResponse


class DocumentIngestionController:
    """
    Controller for the DocumentIngestion feature.

    Class-based controller per §11 CODING-RULES.md. Exposes:
    - POST /Api/V1/DocumentIngestion/UploadDocument — Upload and index a document.
    - GET /Api/V1/DocumentIngestion/GetDocuments — List all ingested documents.
    """

    def __init__(self) -> None:
        self._documentIngestionService = DocumentIngestionService.Current()
        self.Router = APIRouter()

        self.Router.add_api_route(
            ApplicationRouteFactory.DocumentIngestionRoutes.UPLOAD_DOCUMENT,
            self.UploadDocumentAsynchronous,
            methods=["POST"],
        )
        self.Router.add_api_route(
            ApplicationRouteFactory.DocumentIngestionRoutes.GET_DOCUMENTS,
            self.GetDocumentsAsynchronous,
            methods=["GET"],
        )

    async def UploadDocumentAsynchronous(
        self,
        file: UploadFile = File(...),
    ) -> APIResponse[DocumentUploadResponseDTO]:
        """
        Upload, validate, save to disk, parse, chunk, embed, and index a document via multipart/form-data.
        """
        try:
            DocumentIngestionAssertion.Current().AssertUploadFile(file)

            response = await self._documentIngestionService.UploadDocumentAsynchronous(file)

            return APIResponse[DocumentUploadResponseDTO].Succeeded(
                response,
                response.Message,
                200,
            )
        except ValidationException as validationException:
            return APIResponse[DocumentUploadResponseDTO].Failed(
                validationException.Message,
                validationException.ValidationErrors,
                400,
            )
        except Exception as ex:
            return APIResponse[DocumentUploadResponseDTO].Failed(
                f"An unexpected error occurred during document ingestion: {ex}",
                [],
                500,
            )

    async def GetDocumentsAsynchronous(
        self,
    ) -> APIResponse[list[IngestedDocumentDTO]]:
        """
        Retrieve all documents indexed in the knowledge base.
        """
        try:
            documents = await self._documentIngestionService.GetDocumentsAsynchronous()
            return APIResponse[list[IngestedDocumentDTO]].Succeeded(
                documents,
                f"Successfully retrieved {len(documents)} document(s).",
                200,
            )
        except Exception:
            return APIResponse[list[IngestedDocumentDTO]].Failed(
                "An unexpected error occurred while retrieving documents.",
                [],
                500,
            )
