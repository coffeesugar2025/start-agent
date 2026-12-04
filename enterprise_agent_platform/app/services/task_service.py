import hashlib
import json
import uuid
from typing import Any


def calculate_request_hash(
    agent_id: uuid.UUID,
    name: str,
    task_input: dict[str, Any],
) -> str:

    payload = {
        "agent_id": str(agent_id),
        "name": name,
        "input": task_input,
    }

    canonical_payload = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )

    return hashlib.sha256(
        canonical_payload.encode("utf-8")
    ).hexdigest()

import uuid

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import (
    TaskIdempotencyConflictError,
)
from app.repositories.task_repository import TaskRepository
from app.services.agent_registry_service import AgentRegistryService


class TaskService:

    def __init__(self, session: AsyncSession):
        self.session = session

        self.task_repository = TaskRepository(
            session
        )

        self.agent_registry = AgentRegistryService(
            session
        )

    async def create_task(
        self,
        tenant_id: uuid.UUID,
        agent_id: uuid.UUID,
        name: str,
        task_input: dict,
        idempotency_key: str | None = None,
    ):

        request_hash = calculate_request_hash(
            agent_id=agent_id,
            name=name,
            task_input=task_input,
        )

        try:
            async with self.session.begin():

                # 1. 幂等检查
                if idempotency_key is not None:

                    existing = (
                        await self.task_repository
                        .get_by_idempotency_key(
                            tenant_id=tenant_id,
                            idempotency_key=idempotency_key,
                        )
                    )

                    if existing is not None:

                        if existing.request_hash != request_hash:
                            raise TaskIdempotencyConflictError(
                                "Idempotency key was used "
                                "with a different request"
                            )

                        return existing

                # 2. Registry 解析 Agent 和 Published Version
                resolved = await self.agent_registry.resolve(
                    tenant_id=tenant_id,
                    agent_id=agent_id,
                    version=None,
                )

                agent = resolved["agent"]
                version = resolved["version"]

                # 3. 创建任务
                task = await self.task_repository.create(
                    tenant_id=tenant_id,
                    agent_definition_id=agent.id,
                    agent_version_id=version.id,
                    name=name,
                    task_input=task_input,
                    request_hash=request_hash,
                    idempotency_key=idempotency_key,
                )

                return task

        except IntegrityError:
            # 并发请求可能同时通过第一次幂等检查。
            # 唯一索引负责保证最终只有一条记录。
            if idempotency_key is None:
                raise

            existing = (
                await self.task_repository
                .get_by_idempotency_key(
                    tenant_id=tenant_id,
                    idempotency_key=idempotency_key,
                )
            )

            if existing is None:
                raise

            if existing.request_hash != request_hash:
                raise TaskIdempotencyConflictError(
                    "Idempotency key was used "
                    "with a different request"
                )

            return existing

from app.core.exceptions import TaskNotFoundError


async def get_task(
    self,
    tenant_id: uuid.UUID,
    task_id: uuid.UUID,
):

    task = await self.task_repository.get_by_id(
        tenant_id=tenant_id,
        task_id=task_id,
    )

    if task is None:
        raise TaskNotFoundError("Task not found")

    return task
async def list_tasks(
    self,
    tenant_id: uuid.UUID,
    offset: int = 0,
    limit: int = 20,
):

    items = await self.task_repository.list_by_tenant(
        tenant_id=tenant_id,
        offset=offset,
        limit=limit,
    )

    total = await self.task_repository.count_by_tenant(
        tenant_id=tenant_id,
    )

    return {
        "items": items,
        "total": total,
        "offset": offset,
        "limit": limit,
    }

from datetime import UTC, datetime

from app.core.exceptions import (
    InvalidTaskTransitionError,
    TaskNotFoundError,
)
from app.runtime.task_state_machine import validate_transition
from app.runtime.task_status import TaskStatus


async def transition_task(
    self,
    tenant_id: uuid.UUID,
    task_id: uuid.UUID,
    target_status: TaskStatus,
    result: dict | None = None,
    error_code: str | None = None,
    error_message: str | None = None,
):

    async with self.session.begin():

        task = await self.task_repository.get_by_id(
            tenant_id=tenant_id,
            task_id=task_id,
            for_update=True,
        )

        if task is None:
            raise TaskNotFoundError("Task not found")

        current_status = TaskStatus(task.status)

        try:
            validate_transition(
                current=current_status,
                target=target_status,
            )
        except ValueError as exc:
            raise InvalidTaskTransitionError(
                str(exc)
            ) from exc

        now = datetime.now(UTC)

        task.status = target_status.value

        if target_status == TaskStatus.RUNNING:
            task.started_at = task.started_at or now

        if target_status in {
            TaskStatus.SUCCEEDED,
            TaskStatus.FAILED,
            TaskStatus.CANCELLED,
        }:
            task.completed_at = now

        if target_status == TaskStatus.SUCCEEDED:
            task.result = result
            task.error_code = None
            task.error_message = None

        if target_status == TaskStatus.FAILED:
            task.error_code = error_code
            task.error_message = error_message

        await self.session.flush()

        return task

async def cancel_task(
    self,
    tenant_id: uuid.UUID,
    task_id: uuid.UUID,
):

    async with self.session.begin():

        task = await self.task_repository.get_by_id(
            tenant_id=tenant_id,
            task_id=task_id,
            for_update=True,
        )

        if task is None:
            raise TaskNotFoundError("Task not found")

        current_status = TaskStatus(task.status)

        if current_status in {
            TaskStatus.PENDING,
            TaskStatus.QUEUED,
        }:
            target_status = TaskStatus.CANCELLED

        elif current_status == TaskStatus.RUNNING:
            target_status = TaskStatus.CANCEL_REQUESTED

        else:
            raise TaskCancellationError(
                f"Task cannot be cancelled from "
                f"status {current_status.value}"
            )

        validate_transition(
            current=current_status,
            target=target_status,
        )

        task.status = target_status.value

        if target_status == TaskStatus.CANCELLED:
            task.completed_at = datetime.now(UTC)

        await self.session.flush()

        return task