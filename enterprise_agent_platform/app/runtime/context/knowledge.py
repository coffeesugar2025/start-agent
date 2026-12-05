from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class KnowledgeContext:

    knowledge_base_ids: tuple[UUID, ...]

    memory_enabled: bool

    memory_scope: str

    max_retrieval_results: int = 5
