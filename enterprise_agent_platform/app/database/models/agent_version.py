import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class AgentVersion(Base):
    __tablename__ = "agent_versions"

    __table_args__ = (
        UniqueConstraint(
            "agent_definition_id",
            "version",
            name="uq_agent_versions_agent_version",
        ),
        CheckConstraint(
            "status IN ('draft', 'published', 'deprecated')",
            name="ck_agent_versions_status",
        ),
        CheckConstraint(
            "config_schema_version >= 1",
            name="ck_agent_versions_schema_version",
        ),
        CheckConstraint(
            "is_default = FALSE OR status = 'published'",
            name="ck_agent_versions_default_status",
        ),
        CheckConstraint(
            "status = 'draft' OR published_at IS NOT NULL",
            name="ck_agent_versions_published_at",
        ),
        Index(
            "ix_agent_versions_agent_status",
            "agent_definition_id",
            "status",
        ),
        Index(
            "uq_agent_versions_default",
            "agent_definition_id",
            unique=True,
            postgresql_where=text("is_default = TRUE"),
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )

    agent_definition_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(
            "agent_definitions.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )

    version: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default=text("'draft'"),
    )

    config: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
    )

    config_schema_version: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text("1"),
    )

    config_hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
    )

    changelog: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    is_default: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("false"),
    )

    published_at: Mapped[datetime | None] = mapped_column(
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

