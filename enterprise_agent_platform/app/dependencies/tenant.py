import uuid

from fastapi import Header, HTTPException, status


async def get_current_tenant_id(
    x_tenant_id: uuid.UUID = Header(
        alias="X-Tenant-ID"
    ),
) -> uuid.UUID:

    if x_tenant_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Tenant context is required",
        )

    return x_tenant_id