# 11_agent_runtime.py

import asyncio
import uuid

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


# =====================================================
# 1. Task Status
# =====================================================

class TaskStatus(str, Enum):

    CREATED = "created"

    QUEUED = "queued"

    RUNNING = "running"

    RETRYING = "retrying"

    CANCELLING = "cancelling"

    CANCELLED = "cancelled"

    SUCCEEDED = "succeeded"

    FAILED = "failed"

    TIMED_OUT = "timed_out"


# =====================================================
# 2. Task Model
# =====================================================

@dataclass
class RuntimeTask:

    task_id: str

    agent_name: str

    tenant_id: str

    input_data: dict[str, Any]

    max_attempts: int = 3

    timeout: float = 10

    max_steps: int = 10

    status: TaskStatus = TaskStatus.CREATED

    attempt: int = 0

    step_count: int = 0

    result: Any = None

    error: str | None = None

    trace_id: str = field(
        default_factory=lambda: str(uuid.uuid4())
    )


# =====================================================
# 3. Runtime Context
# =====================================================

@dataclass
class RuntimeContext:

    task_id: str

    tenant_id: str

    trace_id: str

    max_steps: int

    step_count: int = 0

    metadata: dict[str, Any] = field(
        default_factory=dict
    )

    def consume_step(self):

        if self.step_count >= self.max_steps:

            raise RuntimeError(
                "Maximum execution steps exceeded"
            )

        self.step_count += 1


# =====================================================
# 4. Retryable Error
# =====================================================

class RetryableError(Exception):

    pass


# =====================================================
# 5. Agent Base
# =====================================================

class BaseAgent:

    def __init__(self, name):

        self.name = name

    async def run(self, context, input_data):

        raise NotImplementedError


# =====================================================
# 6. Example Agent
# =====================================================

class IncidentAgent(BaseAgent):

    def __init__(self):

        super().__init__("incident")

    async def run(self, context, input_data):

        context.consume_step()

        await asyncio.sleep(1)

        service = input_data.get(
            "service",
            "unknown"
        )

        return {

            "status": "success",

            "service": service,

            "findings": [
                "CPU usage is high",
                "Database connection pool is near capacity"
            ]

        }


# =====================================================
# 7. Agent Registry
# =====================================================

class AgentRegistry:

    def __init__(self):

        self.agents = {}

    def register(self, agent):

        if agent.name in self.agents:

            raise ValueError(
                f"Agent already registered: {agent.name}"
            )

        self.agents[agent.name] = agent

    def get(self, name):

        agent = self.agents.get(name)

        if agent is None:

            raise KeyError(
                f"Agent not found: {name}"
            )

        return agent


# =====================================================
# 8. State Manager
# =====================================================

class StateManager:

    ALLOWED_TRANSITIONS = {

        TaskStatus.CREATED: {
            TaskStatus.QUEUED
        },

        TaskStatus.QUEUED: {
            TaskStatus.RUNNING,
            TaskStatus.CANCELLED
        },

        TaskStatus.RUNNING: {
            TaskStatus.RETRYING,
            TaskStatus.SUCCEEDED,
            TaskStatus.FAILED,
            TaskStatus.TIMED_OUT,
            TaskStatus.CANCELLING
        },

        TaskStatus.RETRYING: {
            TaskStatus.RUNNING,
            TaskStatus.FAILED,
            TaskStatus.TIMED_OUT,
            TaskStatus.CANCELLING
        },

        TaskStatus.CANCELLING: {
            TaskStatus.CANCELLED
        }

    }

    def __init__(self):

        self.tasks = {}

    def create(self, task):

        if task.task_id in self.tasks:

            raise ValueError(
                "Task already exists"
            )

        self.tasks[task.task_id] = task

    def get(self, task_id):

        return self.tasks.get(task_id)

    def transition(self, task, new_status):

        allowed = self.ALLOWED_TRANSITIONS.get(
            task.status,
            set()
        )

        if new_status not in allowed:

            raise ValueError(
                f"Invalid transition: "
                f"{task.status} -> {new_status}"
            )

        old_status = task.status

        task.status = new_status

        return old_status, new_status


# =====================================================
# 9. Audit Service
# =====================================================

class AuditService:

    def __init__(self):

        self.events = []

    def record(self, event_type, task):

        self.events.append({

            "event_type": event_type,

            "task_id": task.task_id,

            "trace_id": task.trace_id,

            "tenant_id": task.tenant_id,

            "status": task.status.value,

            "attempt": task.attempt

        })


# =====================================================
# 10. Resource Manager
# =====================================================

class ResourceManager:

    def __init__(self, max_concurrency=5):

        self.semaphore = asyncio.Semaphore(
            max_concurrency
        )

    async def acquire(self):

        await self.semaphore.acquire()

    def release(self):

        self.semaphore.release()


# =====================================================
# 11. Task Scheduler
# =====================================================

class TaskScheduler:

    def __init__(self, resource_manager):

        self.resource_manager = resource_manager

    async def execute(self, operation):

        await self.resource_manager.acquire()

        try:

            return await operation()

        finally:

            self.resource_manager.release()


# =====================================================
# 12. Execution Engine
# =====================================================

class ExecutionEngine:

    def __init__(

        self,

        registry,

        state_manager,

        audit_service

    ):

        self.registry = registry

        self.state_manager = state_manager

        self.audit_service = audit_service

    async def execute_attempt(self, task):

        agent = self.registry.get(
            task.agent_name
        )

        context = RuntimeContext(

            task_id=task.task_id,

            tenant_id=task.tenant_id,

            trace_id=task.trace_id,

            max_steps=task.max_steps

        )

        result = await agent.run(

            context,

            task.input_data

        )

        task.step_count = context.step_count

        return result


# =====================================================
# 13. Agent Runtime
# =====================================================

class AgentRuntime:

    def __init__(

        self,

        registry,

        scheduler,

        engine,

        state_manager,

        audit_service

    ):

        self.registry = registry

        self.scheduler = scheduler

        self.engine = engine

        self.state_manager = state_manager

        self.audit_service = audit_service

        self.running_tasks = {}

    async def run(self, task):

        self.state_manager.create(task)

        self.state_manager.transition(
            task,
            TaskStatus.QUEUED
        )

        self.audit_service.record(
            "task_queued",
            task
        )

        async def operation():

            self.state_manager.transition(
                task,
                TaskStatus.RUNNING
            )

            self.audit_service.record(
                "task_started",
                task
            )

            for attempt in range(
                1,
                task.max_attempts + 1
            ):

                task.attempt = attempt

                try:

                    result = await asyncio.wait_for(

                        self.engine.execute_attempt(
                            task
                        ),

                        timeout=task.timeout

                    )

                    task.result = result

                    self.state_manager.transition(
                        task,
                        TaskStatus.SUCCEEDED
                    )

                    self.audit_service.record(
                        "task_succeeded",
                        task
                    )

                    return result

                except asyncio.TimeoutError:

                    task.error = "Execution timeout"

                    self.state_manager.transition(
                        task,
                        TaskStatus.TIMED_OUT
                    )

                    self.audit_service.record(
                        "task_timed_out",
                        task
                    )

                    raise

                except RetryableError as exc:

                    task.error = str(exc)

                    if attempt >= task.max_attempts:

                        self.state_manager.transition(
                            task,
                            TaskStatus.FAILED
                        )

                        self.audit_service.record(
                            "task_failed",
                            task
                        )

                        raise

                    self.state_manager.transition(
                        task,
                        TaskStatus.RETRYING
                    )

                    self.audit_service.record(
                        "task_retrying",
                        task
                    )

                    await asyncio.sleep(
                        min(2 ** (attempt - 1), 8)
                    )

                    self.state_manager.transition(
                        task,
                        TaskStatus.RUNNING
                    )

                except Exception as exc:

                    task.error = str(exc)

                    self.state_manager.transition(
                        task,
                        TaskStatus.FAILED
                    )

                    self.audit_service.record(
                        "task_failed",
                        task
                    )

                    raise

        current_task = asyncio.current_task()

        self.running_tasks[task.task_id] = current_task

        try:

            return await self.scheduler.execute(
                operation
            )

        except asyncio.CancelledError:

            if task.status in (
                TaskStatus.QUEUED,
                TaskStatus.RUNNING,
                TaskStatus.RETRYING
            ):

                self.state_manager.transition(
                    task,
                    TaskStatus.CANCELLING
                )

                self.state_manager.transition(
                    task,
                    TaskStatus.CANCELLED
                )

                self.audit_service.record(
                    "task_cancelled",
                    task
                )

            raise

        finally:

            self.running_tasks.pop(
                task.task_id,
                None
            )

    def cancel(self, task_id):

        task = self.state_manager.get(
            task_id
        )

        if task is None:

            raise KeyError("Task not found")

        running_task = self.running_tasks.get(
            task_id
        )

        if running_task is None:

            if task.status == TaskStatus.QUEUED:

                self.state_manager.transition(
                    task,
                    TaskStatus.CANCELLED
                )

                self.audit_service.record(
                    "task_cancelled",
                    task
                )

                return

            raise ValueError(
                "Task is not cancellable"
            )

        if task.status in (
            TaskStatus.RUNNING,
            TaskStatus.RETRYING
        ):

            self.state_manager.transition(
                task,
                TaskStatus.CANCELLING
            )

        running_task.cancel()


# =====================================================
# 14. Main
# =====================================================

async def main():

    # Agent Registry

    registry = AgentRegistry()

    registry.register(
        IncidentAgent()
    )

    # State Manager

    state_manager = StateManager()

    # Audit

    audit_service = AuditService()

    # Resource Manager

    resource_manager = ResourceManager(
        max_concurrency=3
    )

    # Scheduler

    scheduler = TaskScheduler(
        resource_manager
    )

    # Execution Engine

    engine = ExecutionEngine(

        registry,

        state_manager,

        audit_service

    )

    # Runtime

    runtime = AgentRuntime(

        registry,

        scheduler,

        engine,

        state_manager,

        audit_service

    )

    # Create Task

    task = RuntimeTask(

        task_id="task-001",

        agent_name="incident",

        tenant_id="tenant-001",

        input_data={
            "service": "order-service"
        },

        timeout=10,

        max_attempts=3,

        max_steps=10

    )

    # Execute

    result = await runtime.run(task)

    print("\nTask Result:")
    print(result)

    print("\nTask Status:")
    print(task.status.value)

    print("\nAudit Events:")

    for event in audit_service.events:

        print(event)


if __name__ == "__main__":

    asyncio.run(main())