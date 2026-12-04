import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class TaskExecution(Base):
    __tablename__ = "task_executions"

    __table_args__ = (
        UniqueConstraint(
            "task_id",
            "sequence_no",
            name="uq_task_executions_sequence",
        ),
        CheckConstraint(
            "max_attempts > 0 AND "
            "attempt_count >= 0 AND "
            "attempt_count <= max_attempts",
            name="ck_task_executions_attempts",
        ),
        CheckConstraint(
            "timeout_seconds > 0",
            name="ck_task_executions_timeout",
        ),
        Index(
            "ix_task_executions_task_id",
            "task_id",
        ),
        Index(
            "ix_task_executions_status",
            "status",
        ),
        Index(
            "ix_task_executions_retry",
            "next_retry_at",
            postgresql_where=text("status = 'RETRY_WAIT'"),
        ),
        Index(
            "uq_task_executions_active",
            "task_id",
            unique=True,
            postgresql_where=text(
                "status IN "
                "('PENDING', 'RUNNING', 'RETRY_WAIT', "
                "'CANCEL_REQUESTED')"
            ),
        ),
        {"extend_existing": True},
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    task_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("agent_tasks.id"),
        nullable=False,
    )

    sequence_no: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="PENDING",
    )

    max_attempts: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=3,
    )

    attempt_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    timeout_seconds: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=600,
    )

    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
    )

    next_retry_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
    )

    error_code: Mapped[str | None] = mapped_column(
        String(100),
    )

    error_message: Mapped[str | None] = mapped_column(
        Text,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )