from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.database import get_db_session
from app.schemas.common import TenantCreate, TenantResponse
from app.services.tenant_service import (
    TenantAlreadyExistsError,
    TenantService,
)


router = APIRouter(
    prefix="/tenants",
    tags=["Tenants"],
)


@router.post(
    "",
    response_model=TenantResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_tenant(
    request: TenantCreate,
    db: AsyncSession = Depends(get_db_session),
):

    service = TenantService(db)

    try:

        tenant = await service.create_tenant(
            name=request.name,
            slug=request.slug,
        )

        return tenant

    except TenantAlreadyExistsError as exc:

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc