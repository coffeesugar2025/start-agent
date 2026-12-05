from app.runtime.engine.models import ExecutionEvent


class GraphStreamAdapter:

    async def convert(
        self,
        *,
        mode: str,
        chunk,
        request,
    ) -> ExecutionEvent | None:

        if mode == "updates":
            return ExecutionEvent(
                event_type="NODE_UPDATED",
                task_id=str(request.task_id),
                execution_id=str(request.execution_id),
                attempt_id=str(request.attempt_id),
                data={
                    "updates": chunk,
                },
            )

        if mode == "messages":
            message_chunk, metadata = chunk

            content = getattr(
                message_chunk,
                "content",
                None,
            )

            if not content:
                return None

            return ExecutionEvent(
                event_type="LLM_TOKEN",
                task_id=str(request.task_id),
                execution_id=str(request.execution_id),
                attempt_id=str(request.attempt_id),
                data={
                    "content": content,
                    "metadata": metadata,
                },
            )

        return None