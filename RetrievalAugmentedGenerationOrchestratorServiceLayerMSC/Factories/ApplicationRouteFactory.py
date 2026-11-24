class ApplicationRouteFactory:
    """
    Central registry of all API route strings.

    Route strings must never be hardcoded in controllers — they must
    always reference this class. All route segment values use PascalCase
    per §13 CODING-RULES.md.

    Usage::

        ApplicationRouteFactory.HealthCheckRoutes.CONTROLLER_URL
        ApplicationRouteFactory.HealthCheckRoutes.STATUS
        ApplicationRouteFactory.HealthCheckRoutes.PING
    """

    class HealthCheckRoutes:
        CONTROLLER_URL: str = "/Api/V1/HealthCheck"
        STATUS: str = "/Api/V1/HealthCheck/Status"
        PING: str = "/Api/V1/HealthCheck/Ping"

    class DocumentIngestionRoutes:
        CONTROLLER_URL: str = "/Api/V1/DocumentIngestion"
        UPLOAD_DOCUMENT: str = "/Api/V1/DocumentIngestion/UploadDocument"
        GET_DOCUMENTS: str = "/Api/V1/DocumentIngestion/GetDocuments"
        UPLOAD_DOCUMENTS_BATCH_STREAM: str = "/Api/V1/DocumentIngestion/UploadDocumentsBatchStream"

    class KnowledgeBaseQueryRoutes:
        CONTROLLER_URL: str = "/Api/V1/KnowledgeBaseQuery"
        ASK_QUESTION: str = "/Api/V1/KnowledgeBaseQuery/AskQuestion"
        ASK_QUESTION_STREAM: str = "/Api/V1/KnowledgeBaseQuery/AskQuestionStream"
        GET_CONVERSATIONS: str = "/Api/V1/KnowledgeBaseQuery/GetConversations"
        GET_CONVERSATION_MESSAGES: str = "/Api/V1/KnowledgeBaseQuery/GetConversationMessages"
