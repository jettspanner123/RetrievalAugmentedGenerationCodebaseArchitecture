from datetime import UTC, datetime
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import BigInteger, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from Database.Entities.BaseEntity import BaseEntity

if TYPE_CHECKING:
    from Database.Entities.ChunkEntity import ChunkEntity


class DocumentEntity(BaseEntity):
    """
    Persistence entity representing an uploaded document in RetreviaKentro.

    Maps to the ``RK_DocumentsTBL`` database table.
    """

    __tablename__ = "RK_DocumentsTBL"

    Id: Mapped[UUID] = mapped_column(
        primary_key=True,
        default=uuid4,
    )
    FileName: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    FileExtension: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )
    FileSize: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
    )
    MimeType: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )
    ContentHash: Mapped[str] = mapped_column(
        String(64),
        unique=True,
        index=True,
        nullable=False,
    )
    Status: Mapped[str] = mapped_column(
        String(50),
        default="Pending",
        nullable=False,
    )
    StoragePath: Mapped[str | None] = mapped_column(
        String(1024),
        nullable=True,
    )
    ChunkCount: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )
    RawContent: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    MetadataJson: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    CreatedAt: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
    )
    UpdatedAt: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
        nullable=False,
    )

    # Relationships
    Chunks: Mapped[list["ChunkEntity"]] = relationship(
        "ChunkEntity",
        back_populates="Document",
        cascade="all, delete-orphan",
    )
