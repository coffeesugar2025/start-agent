from dataclasses import dataclass
from uuid import UUID
@dataclass(frozen=True, slots=True)
class AgentContext:
    agent_id: UUID

    agent_version_id: UUID

    agent_name: str

    agent_config: dict