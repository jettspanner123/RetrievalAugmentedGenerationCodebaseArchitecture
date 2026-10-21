from datetime import UTC, datetime
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from Database.Entities.BaseEntity import BaseEntity

if TYPE_CHECKING:
    from Database.Entities.ConversationEntity import ConversationEntity


class MessageEntity(BaseEntity):
    """
    Persistence entity representing a single message turn in a conversation.

    Maps to the ``RK_MessagesTBL`` database table.
    """

    __tablename__ = "RK_MessagesTBL"

    Id: Mapped[UUID] = mapped_column(
        primary_key=True,
        default=uuid4,
    )
    ConversationId: Mapped[UUID] = mapped_column(
        ForeignKey("RK_ConversationsTBL.Id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    Role: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )
    Content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    CitationsJson: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    CreatedAt: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
    )

    # Relationships
    Conversation: Mapped["ConversationEntity"] = relationship(
        "ConversationEntity",
        back_populates="Messages",
    )
