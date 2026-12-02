from typing import Any
from pydantic import BaseModel, Field


class ContextItem(BaseModel):

    source: str

    content: str

    priority: int = 1


class ContextRequest(BaseModel):

    task_id: str

    system_prompt: str

    user_input: str

    history: list[dict[str, Any]] = Field(
        default_factory=list
    )

    memory: list[ContextItem] = Field(
        default_factory=list
    )

    rag: list[ContextItem] = Field(
        default_factory=list
    )

    tool_results: list[ContextItem] = Field(
        default_factory=list
    )


class TokenBudget:

    def __init__(
        self,
        context_window: int,
        output_reserve: int,
        safety_margin: int
    ):

        self.available = (
            context_window
            - output_reserve
            - safety_margin
        )

    def estimate(self, text: str) -> int:

        return max(1, len(text) // 4)


class ContextEngine:

    def __init__(
        self,
        budget: TokenBudget
    ):

        self.budget = budget

    def select_items(
        self,
        items: list[ContextItem]
    ):

        return sorted(
            items,
            key=lambda item: item.priority,
            reverse=True
        )

    def build(
        self,
        request: ContextRequest
    ):

        history = request.history[-10:]

        memory = self.select_items(
            request.memory
        )

        rag = self.select_items(
            request.rag
        )

        tools = self.select_items(
            request.tool_results
        )

        sections = [
            request.system_prompt,
            f"Task ID: {request.task_id}",
            f"User Input: {request.user_input}"
        ]

        sections.append("Recent History:")

        for item in history:

            sections.append(
                f"{item['role']}: {item['content']}"
            )

        sections.append("Memory:")

        for item in memory:

            sections.append(item.content)

        sections.append("RAG:")

        for item in rag:

            sections.append(item.content)

        sections.append("Tool Results:")

        for item in tools:

            sections.append(item.content)

        context = "\n".join(sections)

        estimated_tokens = self.budget.estimate(
            context
        )

        if estimated_tokens > self.budget.available:

            raise ValueError(
                "Context exceeds token budget"
            )

        return {
            "task_id": request.task_id,
            "context": context,
            "estimated_tokens": estimated_tokens,
            "budget": self.budget.available
        }


if __name__ == "__main__":

    budget = TokenBudget(
        context_window=32000,
        output_reserve=5000,
        safety_margin=2000
    )

    engine = ContextEngine(budget)

    request = ContextRequest(
        task_id="task-001",

        system_prompt=(
            "You are an enterprise IT diagnostic agent."
        ),

        user_input=(
            "Production order service is slow."
        ),

        history=[
            {
                "role": "user",
                "content": "订单服务响应缓慢"
            },
            {
                "role": "assistant",
                "content": "我将检查数据库状态"
            }
        ],

        memory=[
            ContextItem(
                source="historical_incident",
                content="历史故障与连接池耗尽有关",
                priority=10
            )
        ],

        rag=[
            ContextItem(
                source="database_sop",
                content="检查数据库连接池和连接泄漏",
                priority=9
            )
        ],

        tool_results=[
            ContextItem(
                source="query_logs",
                content="Database connection timeout",
                priority=10
            )
        ]
    )

    result = engine.build(request)

    print(result["context"])

    print(
        f"Estimated Tokens: "
        f"{result['estimated_tokens']}"
    )