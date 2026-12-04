# app/services/execution_service.py

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.agent_task import AgentTask
from app.database.models.task_execution import TaskExecution
from app.runtime.execution_status import ExecutionStatus


class ExecutionService:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_execution(
        self,
        task_id: uuid.UUID,
        max_attempts: int = 3,
        timeout_seconds: int = 600,
    ) -> TaskExecution:

        async with self.session.begin():

            result = await self.session.execute(
                select(AgentTask)
                .where(AgentTask.id == task_id)
                .with_for_update()
            )

            task = result.scalar_one_or_none()

            if task is None:
                raise ValueError("Task not found")

            if task.status not in {"PENDING", "QUEUED"}:
                raise ValueError(
                    f"Task cannot be executed: {task.status}"
                )

            sequence_result = await self.session.execute(
                select(
                    TaskExecution.sequence_no
                )
                .where(
                    TaskExecution.task_id == task_id
                )
                .order_by(
                    TaskExecution.sequence_no.desc()
                )
                .limit(1)
            )

            previous_sequence = sequence_result.scalar_one_or_none()
            sequence_no = (
                previous_sequence + 1
                if previous_sequence is not None
                else 1
            )

            execution = TaskExecution(
                task_id=task_id,
                sequence_no=sequence_no,
                status=ExecutionStatus.PENDING.value,
                max_attempts=max_attempts,
                attempt_count=0,
                timeout_seconds=timeout_seconds,
            )

            self.session.add(execution)

            task.status = "QUEUED"

            await self.session.flush()

        return execution

from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from app.database.models.agent_task import AgentTask
from app.database.models.task_execution import TaskExecution
from app.database.models.task_attempt import TaskAttempt
from app.runtime.execution_status import ExecutionStatus
from app.runtime.attempt_status import AttemptStatus


async def start_attempt(
    self,
    execution_id: uuid.UUID,
    worker_id: str,
) -> TaskAttempt:

    async with self.session.begin():

        result = await self.session.execute(
            select(TaskExecution)
            .where(TaskExecution.id == execution_id)
            .with_for_update()
        )

        execution = result.scalar_one_or_none()

        if execution is None:
            raise ValueError("Execution not found")

        if execution.status not in {
            ExecutionStatus.PENDING.value,
            ExecutionStatus.RETRY_WAIT.value,
        }:
            raise ValueError(
                f"Execution cannot start: {execution.status}"
            )

        if execution.attempt_count >= execution.max_attempts:
            raise ValueError("Maximum attempts reached")

        task_result = await self.session.execute(
            select(AgentTask)
            .where(AgentTask.id == execution.task_id)
            .with_for_update()
        )

        task = task_result.scalar_one()

        if task.status == "CANCEL_REQUESTED":
            raise ValueError("Task cancellation requested")

        if task.status not in {"QUEUED", "RUNNING"}:
            raise ValueError(
                f"Task cannot start: {task.status}"
            )

        now = datetime.now(timezone.utc)

        if (
            execution.status == ExecutionStatus.RETRY_WAIT.value
            and execution.next_retry_at is not None
            and execution.next_retry_at > now
        ):
            raise ValueError("Retry time has not arrived")

        attempt_no = execution.attempt_count + 1

        attempt = TaskAttempt(
            execution_id=execution.id,
            attempt_no=attempt_no,
            status=AttemptStatus.RUNNING.value,
            worker_id=worker_id,
            retryable=False,
            started_at=now,
            heartbeat_at=now,
            lease_expires_at=now + timedelta(seconds=60),
        )

        self.session.add(attempt)

        execution.attempt_count = attempt_no
        execution.status = ExecutionStatus.RUNNING.value
        execution.next_retry_at = None

        if execution.started_at is None:
            execution.started_at = now

        task.status = "RUNNING"

        await self.session.flush()

    return attempt

from datetime import datetime, timezone

from sqlalchemy import select

from app.database.models.agent_task import AgentTask
from app.database.models.task_execution import TaskExecution
from app.database.models.task_attempt import TaskAttempt


async def complete_attempt(
    self,
    attempt_id: uuid.UUID,
    result_data: dict,
) -> None:

    async with self.session.begin():

        attempt_result = await self.session.execute(
            select(TaskAttempt)
            .where(TaskAttempt.id == attempt_id)
            .with_for_update()
        )

        attempt = attempt_result.scalar_one_or_none()

        if attempt is None:
            raise ValueError("Attempt not found")

        if attempt.status != "RUNNING":
            raise ValueError("Attempt is not running")

        execution_result = await self.session.execute(
            select(TaskExecution)
            .where(TaskExecution.id == attempt.execution_id)
            .with_for_update()
        )

        execution = execution_result.scalar_one()

        task_result = await self.session.execute(
            select(AgentTask)
            .where(AgentTask.id == execution.task_id)
            .with_for_update()
        )

        task = task_result.scalar_one()

        now = datetime.now(timezone.utc)

        attempt.status = "SUCCEEDED"
        attempt.completed_at = now

        if attempt.started_at:
            attempt.duration_ms = int(
                (now - attempt.started_at).total_seconds() * 1000
            )

        execution.status = "SUCCEEDED"
        execution.completed_at = now
        execution.next_retry_at = None

        task.status = "SUCCEEDED"
        task.result = result_data
        task.completed_at = now

        await self.session.flush()

from datetime import datetime, timezone

from sqlalchemy import select

from app.database.models.agent_task import AgentTask
from app.database.models.task_execution import TaskExecution
from app.database.models.task_attempt import TaskAttempt
from app.runtime.retry_policy import RetryPolicy


async def fail_attempt(
    self,
    attempt_id: uuid.UUID,
    error_code: str,
    error_message: str,
    retryable: bool,
    retry_policy: RetryPolicy,
) -> None:

    async with self.session.begin():

        attempt_result = await self.session.execute(
            select(TaskAttempt)
            .where(TaskAttempt.id == attempt_id)
            .with_for_update()
        )

        attempt = attempt_result.scalar_one_or_none()

        if attempt is None:
            raise ValueError("Attempt not found")

        if attempt.status != "RUNNING":
            raise ValueError("Attempt is not running")

        execution_result = await self.session.execute(
            select(TaskExecution)
            .where(TaskExecution.id == attempt.execution_id)
            .with_for_update()
        )

        execution = execution_result.scalar_one()

        task_result = await self.session.execute(
            select(AgentTask)
            .where(AgentTask.id == execution.task_id)
            .with_for_update()
        )

        task = task_result.scalar_one()

        now = datetime.now(timezone.utc)

        # 1. 保存本次 Attempt 失败记录
        attempt.status = "FAILED"
        attempt.retryable = retryable
        attempt.error_code = error_code
        attempt.error_message = error_message
        attempt.completed_at = now

        if attempt.started_at:
            attempt.duration_ms = int(
                (now - attempt.started_at).total_seconds() * 1000
            )

        # 2. 判断是否可以重试
        can_retry = (
            retry_policy.should_retry(
                retryable=retryable,
                failed_attempt_no=attempt.attempt_no,
            )
            and task.status != "CANCEL_REQUESTED"
        )

        if can_retry:
            execution.status = "RETRY_WAIT"
            execution.next_retry_at = (
                retry_policy.next_retry_at(attempt.attempt_no)
            )

            execution.error_code = error_code
            execution.error_message = error_message

            # Task 仍然处于处理中
            task.status = "RUNNING"

        else:
            execution.status = "FAILED"
            execution.completed_at = now
            execution.next_retry_at = None
            execution.error_code = error_code
            execution.error_message = error_message

            task.status = "FAILED"
            task.error_code = error_code
            task.error_message = error_message
            task.completed_at = now

        await self.session.flush()

async def request_cancel(
    self,
    execution_id: uuid.UUID,
) -> None:
    """
    将 Execution 标记为 CANCEL_REQUESTED。
    同时更新所属 AgentTask。
    后续通过事件通知 Worker。
    """
    ...


async def complete_cancellation(
    self,
    execution_id: uuid.UUID,
    attempt_id: uuid.UUID | None = None,
) -> None:
    """
    Worker 确认停止后，完成取消状态更新。
    """
    ...