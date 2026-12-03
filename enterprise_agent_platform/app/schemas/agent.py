import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class AgentDefinitionCreate(BaseModel):
    name: str = Field(
        min_length=1,
        max_length=200,
    )

    slug: str = Field(
        min_length=1,
        max_length=100,
        pattern=r"^[a-z0-9-]+$",
    )

    description: str | None = None

    category: str = Field(
        default="general",
        max_length=100,
    )


class AgentDefinitionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    tenant_id: uuid.UUID

    name: str
    slug: str
    description: str | None
    category: str

    is_enabled: bool

    created_at: datetime
    updated_at: datetime