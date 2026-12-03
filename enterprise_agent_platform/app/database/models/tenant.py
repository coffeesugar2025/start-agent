import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


def utc_now() -> datetime:

    return datetime.now(timezone.utc)


class Tenant(Base):

    __tablename__ = "tenants"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),

        primary_key=True,

        default=uuid.uuid4,
    )

    name: Mapped[str] = mapped_column(
        String(200),

        nullable=False,
    )

    slug: Mapped[str] = mapped_column(
        String(100),

        unique=True,

        index=True,

        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,

        default=True,

        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),

        default=utc_now,

        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),

        default=utc_now,

        onupdate=utc_now,

        nullable=False,
    )