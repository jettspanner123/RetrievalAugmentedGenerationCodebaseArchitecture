from datetime import UTC, datetime
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from Database.Entities.BaseEntity import BaseEntity

if TYPE_CHECKING:
    from Database.Entities.MessageEntity import MessageEntity


class ConversationEntity(BaseEntity):
    """
    Persistence entity representing a multi-turn conversation session.

    Maps to the ``RK_ConversationsTBL`` database table.
    """

    __tablename__ = "RK_ConversationsTBL"

    Id: Mapped[UUID] = mapped_column(
        primary_key=True,
        default=uuid4,
    )
    Title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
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
    Messages: Mapped[list["MessageEntity"]] = relationship(
        "MessageEntity",
        back_populates="Conversation",
        cascade="all, delete-orphan",
        order_by="MessageEntity.CreatedAt.asc()",
    )
