from typing import ClassVar

from pydantic_settings import BaseSettings, SettingsConfigDict


class SettingsService(BaseSettings):
    """
    Application settings loaded from environment variables / .env file.

    Singleton-safe — stateless configuration consumed application-wide.
    All secrets and environment-specific values come from here, never
    hardcoded.
    """

    _current: ClassVar["SettingsService | None"] = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # --- Application ---

    APPLICATION_NAME: str = "RetrievalAugmentedGenerationOrchestrator"
    ENVIRONMENT_NAME: str = "Development"

    # --- Database (PostgreSQL + pgvector via psycopg3 async) ---

    DATABASE_URL: str = (
        "postgresql+psycopg://postgres:postgres@localhost:5432/RetreviaKentroApplicationDatabase"
    )
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20
    DATABASE_POOL_TIMEOUT: int = 30

    # --- Ollama (local inference) ---

    OLLAMA_BASE_URL: str = "http://localhost:11434"
    GENERATION_MODEL: str = "qwen2.5:3b"
    EMBEDDING_MODEL: str = "bge-m3"
    RERANKING_MODEL: str = "qllama/bge-reranker-v2-m3"

    # --- API ---

    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000

    # --- Storage ---

    DOCUMENT_STORAGE_PATH: str = "KnowledgeBaseStorage/KnowledgeBaseDocuments"

    @classmethod
    def Current(cls) -> "SettingsService":
        if cls._current is None:
            cls._current = cls()
        return cls._current
