from datetime import UTC, datetime
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from pgvector.sqlalchemy import Vector
from sqlalchemy import DateTime, ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from Database.Entities.BaseEntity import BaseEntity

if TYPE_CHECKING:
    from Database.Entities.DocumentEntity import DocumentEntity


class ChunkEntity(BaseEntity):
    """
    Persistence entity representing a chunked section of a document,
    including its 1024-dimensional embedding vector (bge-m3).

    Maps to the ``RK_ChunksTBL`` database table.
    """

    __tablename__ = "RK_ChunksTBL"

    Id: Mapped[UUID] = mapped_column(
        primary_key=True,
        default=uuid4,
    )
    DocumentId: Mapped[UUID] = mapped_column(
        ForeignKey("RK_DocumentsTBL.Id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    ChunkIndex: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
    Content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    TokenCount: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
    Embedding = mapped_column(
        Vector(1024),
        nullable=True,
    )
    CreatedAt: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
    )

    # Relationships
    Document: Mapped["DocumentEntity"] = relationship(
        "DocumentEntity",
        back_populates="Chunks",
    )
