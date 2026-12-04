import uuid
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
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


class TaskAttempt(Base):
    __tablename__ = "task_attempts"

    __table_args__ = (
        UniqueConstraint(
            "execution_id",
            "attempt_no",
            name="uq_task_attempts_number",
        ),
        CheckConstraint(
            "attempt_no > 0",
            name="ck_task_attempts_number",
        ),
        CheckConstraint(
            "duration_ms IS NULL OR duration_ms >= 0",
            name="ck_task_attempts_duration",
        ),
        Index(
            "ix_task_attempts_execution_id",
            "execution_id",
        ),
        Index(
            "ix_task_attempts_status",
            "status",
        ),
        Index(
            "ix_task_attempts_worker",
            "worker_id",
        ),
        Index(
            "ix_task_attempts_expired_lease",
            "lease_expires_at",
            postgresql_where=text("status = 'RUNNING'"),
        ),
        Index(
            "uq_task_attempts_running",
            "execution_id",
            unique=True,
            postgresql_where=text("status = 'RUNNING'"),
        ),
        {"extend_existing": True},
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    execution_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("task_executions.id"),
        nullable=False,
    )

    attempt_no: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="RUNNING",
    )

    worker_id: Mapped[str | None] = mapped_column(
        String(200),
    )

    retryable: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    error_code: Mapped[str | None] = mapped_column(
        String(100),
    )

    error_message: Mapped[str | None] = mapped_column(
        Text,
    )

    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
    )

    heartbeat_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
    )

    lease_expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
    )

    duration_ms: Mapped[int | None] = mapped_column(
        BigInteger,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )