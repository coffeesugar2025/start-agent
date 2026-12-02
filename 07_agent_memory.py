from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from uuid import uuid4


# =====================================
# 1. Memory Record
# =====================================

@dataclass
class MemoryRecord:

    memory_id: str

    memory_type: str

    content: str

    source: str

    tenant_id: str

    created_at: datetime

    updated_at: datetime

    importance: int = 1

    confidence: float = 1.0

    metadata: dict = field(
        default_factory=dict
    )


# =====================================
# 2. Memory Store
# =====================================

class InMemoryStore:

    def __init__(self):

        self.records = {}

    def save(
        self,
        memory: MemoryRecord
    ):

        self.records[memory.memory_id] = memory

    def get(
        self,
        memory_id: str,
        tenant_id: str
    ):

        memory = self.records.get(memory_id)

        if memory is None:
            return None

        if memory.tenant_id != tenant_id:
            return None

        return memory

    def list_by_tenant(
        self,
        tenant_id: str
    ):

        return [
            memory
            for memory in self.records.values()
            if memory.tenant_id == tenant_id
        ]

    def delete(
        self,
        memory_id: str,
        tenant_id: str
    ):

        memory = self.get(
            memory_id,
            tenant_id
        )

        if memory is not None:

            del self.records[memory_id]


# =====================================
# 3. Memory Writer
# =====================================

class MemoryWriter:

    def __init__(
        self,
        store: InMemoryStore
    ):

        self.store = store

    def write(
        self,
        memory_type: str,
        content: str,
        source: str,
        tenant_id: str,
        importance: int = 1,
        confidence: float = 1.0
    ):

        if not content.strip():
            raise ValueError(
                "Memory content cannot be empty"
            )

        if not 0 <= confidence <= 1:
            raise ValueError(
                "Confidence must be between 0 and 1"
            )

        now = datetime.now()

        memory = MemoryRecord(
            memory_id=str(uuid4()),

            memory_type=memory_type,

            content=content,

            source=source,

            tenant_id=tenant_id,

            created_at=now,

            updated_at=now,

            importance=importance,

            confidence=confidence
        )

        self.store.save(memory)

        return memory


# =====================================
# 4. Memory Retriever
# =====================================

class MemoryRetriever:

    def __init__(
        self,
        store: InMemoryStore
    ):

        self.store = store

    def retrieve(
        self,
        query: str,
        tenant_id: str,
        top_k: int = 5
    ):

        query_words = set(
            query.lower().split()
        )

        results = []

        memories = self.store.list_by_tenant(
            tenant_id
        )

        for memory in memories:

            content_words = set(
                memory.content.lower().split()
            )

            relevance = len(
                query_words & content_words
            )

            score = (
                relevance
                + memory.importance * 0.1
            )

            if relevance > 0:

                results.append(
                    (score, memory)
                )

        results.sort(
            key=lambda item: item[0],
            reverse=True
        )

        return [
            memory
            for score, memory in results[:top_k]
        ]


# =====================================
# 5. Memory Updater
# =====================================

class MemoryUpdater:

    def __init__(
        self,
        store: InMemoryStore
    ):

        self.store = store

    def update(
        self,
        memory_id: str,
        tenant_id: str,
        new_content: str
    ):

        memory = self.store.get(
            memory_id,
            tenant_id
        )

        if memory is None:

            raise ValueError(
                "Memory not found"
            )

        if not new_content.strip():

            raise ValueError(
                "New content cannot be empty"
            )

        memory.content = new_content

        memory.updated_at = datetime.now()

        return memory


# =====================================
# 6. Memory Manager
# =====================================

class MemoryManager:

    def __init__(self):

        self.store = InMemoryStore()

        self.writer = MemoryWriter(
            self.store
        )

        self.retriever = MemoryRetriever(
            self.store
        )

        self.updater = MemoryUpdater(
            self.store
        )

    def remember(
        self,
        memory_type: str,
        content: str,
        source: str,
        tenant_id: str,
        importance: int = 1,
        confidence: float = 1.0
    ):

        return self.writer.write(
            memory_type=memory_type,
            content=content,
            source=source,
            tenant_id=tenant_id,
            importance=importance,
            confidence=confidence
        )

    def recall(
        self,
        query: str,
        tenant_id: str,
        top_k: int = 5
    ):

        return self.retriever.retrieve(
            query=query,
            tenant_id=tenant_id,
            top_k=top_k
        )


# =====================================
# 7. Demo
# =====================================

if __name__ == "__main__":

    manager = MemoryManager()

    # 写入历史故障记忆
    memory = manager.remember(
        memory_type="episodic",

        content=(
            "订单服务曾发生数据库连接池耗尽故障"
        ),

        source="incident-001",

        tenant_id="tenant-A",

        importance=10,

        confidence=0.95
    )

    # 写入业务事实
    manager.remember(
        memory_type="semantic",

        content=(
            "订单服务使用 PostgreSQL 数据库"
        ),

        source="service_inventory",

        tenant_id="tenant-A",

        importance=8
    )

    # 写入用户偏好
    manager.remember(
        memory_type="user",

        content=(
            "用户希望诊断报告使用中文"
        ),

        source="user_feedback",

        tenant_id="tenant-A",

        importance=7
    )

    # 检索记忆
    results = manager.recall(
        query="订单服务数据库连接池",
        tenant_id="tenant-A",
        top_k=5
    )

    print("Retrieved Memories:")

    for item in results:

        print(
            item.memory_type,
            item.content
        )

    # 更新记忆
    manager.updater.update(
        memory_id=memory.memory_id,

        tenant_id="tenant-A",

        new_content=(
            "订单服务曾发生数据库连接池耗尽，"
            "原因与连接释放不及时有关。"
        )
    )

    print("Memory Updated")