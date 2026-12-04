import uuid

from fastapi import (
    APIRouter,
    Depends,
    Header,
    status,
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.database import get_db_session
from app.dependencies.tenant import get_current_tenant_id

from app.schemas.task import (
    AgentTaskCreate,
    AgentTaskResponse,
    AgentTaskListResponse,
)

from app.services.task_service import TaskService


router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"],
)


@router.post(
    "",
    response_model=AgentTaskResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_task(
    payload: AgentTaskCreate,
    idempotency_key: str | None = Header(
        default=None,
        alias="Idempotency-Key",
        max_length=128,
    ),
    tenant_id: uuid.UUID = Depends(
        get_current_tenant_id
    ),
    session: AsyncSession = Depends(
        get_db_session
    ),
):

    service = TaskService(session)

    return await service.create_task(
        tenant_id=tenant_id,
        agent_id=payload.agent_id,
        name=payload.name,
        task_input=payload.input,
        idempotency_key=idempotency_key,
    )

@router.get(
    "/{task_id}",
    response_model=AgentTaskResponse,
)
async def get_task(
    task_id: uuid.UUID,
    tenant_id: uuid.UUID = Depends(
        get_current_tenant_id
    ),
    session: AsyncSession = Depends(
        get_db_session
    ),
):

    service = TaskService(session)

    return await service.get_task(
        tenant_id=tenant_id,
        task_id=task_id,
    )

@router.get(
    "",
    response_model=AgentTaskListResponse,
)
async def list_tasks(
    offset: int = 0,
    limit: int = 20,
    tenant_id: uuid.UUID = Depends(
        get_current_tenant_id
    ),
    session: AsyncSession = Depends(
        get_db_session
    ),
):

    limit = min(max(limit, 1), 100)
    offset = max(offset, 0)

    service = TaskService(session)

    return await service.list_tasks(
        tenant_id=tenant_id,
        offset=offset,
        limit=limit,
    )


@router.post(
    "/{task_id}/cancel",
    response_model=AgentTaskResponse,
)
async def cancel_task(
    task_id: uuid.UUID,
    tenant_id: uuid.UUID = Depends(
        get_current_tenant_id
    ),
    session: AsyncSession = Depends(
        get_db_session
    ),
):

    service = TaskService(session)

    return await service.cancel_task(
        tenant_id=tenant_id,
        task_id=task_id,
    )