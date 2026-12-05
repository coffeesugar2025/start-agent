from dataclasses import dataclass
from typing import Any
@dataclass(frozen=True, slots=True)
class AuthorizedTool:
    tool_id: str

    name: str

    required_permissions: frozenset[str]

    risk_level: str

    implementation: Any


@dataclass(frozen=True, slots=True)
class ToolContext:
    tools: tuple[AuthorizedTool, ...]
