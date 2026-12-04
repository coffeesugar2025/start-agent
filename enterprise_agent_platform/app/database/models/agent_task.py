import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKeyConstraint,
    Index,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class AgentTask(Base):
    __tablename__ = "agent_tasks"

    __table_args__ = (
        ForeignKeyConstraint(
            ["agent_definition_id", "tenant_id"],
            [
                "agent_definitions.id",
                "agent_definitions.tenant_id",
            ],
            name="fk_agent_tasks_tenant_agent",
            ondelete="RESTRICT",
        ),
        ForeignKeyConstraint(
            ["agent_version_id", "agent_definition_id"],
            [
                "agent_versions.id",
                "agent_versions.agent_definition_id",
            ],
            name="fk_agent_tasks_agent_version",
            ondelete="RESTRICT",
        ),
        CheckConstraint(
            """
            status IN (
                'pending',
                'queued',
                'running',
                'succeeded',
                'failed',
                'cancel_requested',
                'cancelled'
            )
            """,
            name="ck_agent_tasks_status",
        ),
        CheckConstraint(
            """
            status NOT IN ('succeeded', 'failed', 'cancelled')
            OR completed_at IS NOT NULL
            """,
            name="ck_agent_tasks_completed_at",
        ),
        CheckConstraint(
            """
            status NOT IN (
                'running',
                'succeeded',
                'failed',
                'cancel_requested'
            )
            OR started_at IS NOT NULL
            """,
            name="ck_agent_tasks_started_at",
        ),
        Index(
            "ix_agent_tasks_tenant_created",
            "tenant_id",
            "created_at",
        ),
        Index(
            "ix_agent_tasks_status_created",
            "status",
            "created_at",
        ),
        Index(
            "ix_agent_tasks_agent_created",
            "agent_definition_id",
            "created_at",
        ),
        Index(
            "uq_agent_tasks_tenant_idempotency",
            "tenant_id",
            "idempotency_key",
            unique=True,
            postgresql_where=text(
                "idempotency_key IS NOT NULL"
            ),
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )

    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
    )

    agent_definition_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
    )

    agent_version_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
    )

    name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        server_default=text("'pending'"),
    )

    input: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
    )

    result: Mapped[dict[str, Any] | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    error_code: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    error_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    idempotency_key: Mapped[str | None] = mapped_column(
        String(128),
        nullable=True,
    )

    request_hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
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

    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )