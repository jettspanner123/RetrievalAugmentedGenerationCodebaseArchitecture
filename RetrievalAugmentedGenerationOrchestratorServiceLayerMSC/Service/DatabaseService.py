from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from Service.SettingsService import SettingsService


class DatabaseService:
    """
    Manages the async SQLAlchemy engine and session factory.

    Singleton — the engine is application-wide and expensive to create.
    Per-request ``AsyncSession`` instances are created via
    ``GetDatabaseSessionAsynchronous()``, which must be used as a
    FastAPI dependency (``Depends(GetDatabaseSessionAsynchronous)``).

    The ``AsyncSession`` itself is never Singleton (§6 CODING-RULES.md).
    """

    _current: "DatabaseService | None" = None

    def __init__(self) -> None:
        if DatabaseService._current is not None:
            raise RuntimeError("DatabaseService is a Singleton; use DatabaseService.Current().")

        settings = SettingsService.Current()

        self._engine: AsyncEngine = create_async_engine(
            settings.DATABASE_URL,
            pool_size=settings.DATABASE_POOL_SIZE,
            max_overflow=settings.DATABASE_MAX_OVERFLOW,
            pool_timeout=settings.DATABASE_POOL_TIMEOUT,
            echo=False,
        )

        self._sessionMaker: async_sessionmaker[AsyncSession] = async_sessionmaker(
            self._engine,
            class_=AsyncSession,
            expire_on_commit=False,
        )

        DatabaseService._current = self

    @classmethod
    def Current(cls) -> "DatabaseService":
        if cls._current is None:
            cls._current = cls()
        return cls._current

    @property
    def Engine(self) -> AsyncEngine:
        return self._engine

    @property
    def SessionMaker(self) -> async_sessionmaker[AsyncSession]:
        return self._sessionMaker

    async def GetDatabaseSessionAsynchronous(self) -> AsyncGenerator[AsyncSession, None]:
        """
        FastAPI dependency that yields a per-request ``AsyncSession``.

        Usage::

            async def MyEndpoint(
                session: AsyncSession = Depends(GetDatabaseSessionAsynchronous),
            ): ...
        """
        async with self._sessionMaker() as session:
            yield session

    async def DisposeAsynchronous(self) -> None:
        """Dispose the engine connection pool. Call on application shutdown."""
        await self._engine.dispose()
