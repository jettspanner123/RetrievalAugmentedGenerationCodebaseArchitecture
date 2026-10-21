import sys

if sys.platform == "win32":
    import asyncio

    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from Features.DocumentIngestion.DocumentIngestionController import DocumentIngestionController
from Features.HealthCheck.HealthCheckController import HealthCheckController
from Features.KnowledgeBaseQuery.KnowledgeBaseQueryController import KnowledgeBaseQueryController
from Service.DatabaseService import DatabaseService
from Service.SettingsService import SettingsService


class Application:
    """
    Application bootstrap — assembles the FastAPI app, wires controllers,
    and manages the application lifecycle (startup / shutdown).

    Usage::

        uvicorn main:App --host 0.0.0.0 --port 8000
    """

    _app: FastAPI | None = None

    @classmethod
    def GetApplication(cls) -> FastAPI:
        if cls._app is None:
            cls._app = cls._BuildApplication()
        return cls._app

    @staticmethod
    def _BuildApplication() -> FastAPI:
        @asynccontextmanager
        async def Lifespan(app: FastAPI) -> AsyncGenerator[None, None]:  # noqa: ARG001
            # --- Startup ---
            # Eagerly initialize Singletons to surface misconfiguration early.
            DatabaseService.Current()

            yield

            # --- Shutdown ---
            await DatabaseService.Current().DisposeAsynchronous()

        settings = SettingsService.Current()

        app = FastAPI(
            title=settings.APPLICATION_NAME,
            version="1.0.0",
            docs_url="/docs",
            redoc_url=None,
            lifespan=Lifespan,
        )

        # Wire controllers
        healthCheckController = HealthCheckController()
        app.include_router(
            healthCheckController.Router,
            tags=["HealthCheck"],
        )

        documentIngestionController = DocumentIngestionController()
        app.include_router(
            documentIngestionController.Router,
            tags=["DocumentIngestion"],
        )

        knowledgeBaseQueryController = KnowledgeBaseQueryController()
        app.include_router(
            knowledgeBaseQueryController.Router,
            tags=["KnowledgeBaseQuery"],
        )

        return app


# Module-level instance consumed by uvicorn:
#   uvicorn main:App --host 0.0.0.0 --port 8000
App = Application.GetApplication()
