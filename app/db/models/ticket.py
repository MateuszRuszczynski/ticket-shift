import enum
import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.models.user import User


class TicketStatus(enum.StrEnum):
    PENDING_ANALYSIS = "pending_analysis"
    ANALYSIS_FAILED = "analysis_failed"
    AWAITING_AGENT_REVIEW = "awaiting_agent_review"
    ANSWERED = "answered"


class Ticket(Base):
    __tablename__ = "tickets"
    __table_args__ = (
        CheckConstraint(
            "ai_analysis_count BETWEEN 0 AND 3", name="ai_analysis_count_range"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text)
    status: Mapped[TicketStatus] = mapped_column(
        Enum(
            TicketStatus,
            name="ticket_status",
            values_callable=lambda e: [m.value for m in e],
        ),
        default=TicketStatus.PENDING_ANALYSIS,
        index=True,
    )
    owner_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), index=True
    )
    assigned_agent_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), index=True
    )
    ai_analysis_count: Mapped[int] = mapped_column(Integer, default=0)
    ai_category: Mapped[str | None] = mapped_column(String(100))
    ai_priority: Mapped[str | None] = mapped_column(String(20))
    ai_draft: Mapped[str | None] = mapped_column(Text)
    final_answer: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    owner: Mapped[User] = relationship(foreign_keys=[owner_id])
    assigned_agent: Mapped[User | None] = relationship(foreign_keys=[assigned_agent_id])
