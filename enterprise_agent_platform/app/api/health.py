from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.dependencies.database import get_db_session


router = APIRouter()

logger = get_logger(__name__)


@router.get("/health/live")
async def liveness():

    return {
        "status": "alive"
    }


@router.get("/health/ready")
async def readiness(
    db: AsyncSession = Depends(get_db_session)
):

    try:

        await db.execute(text("SELECT 1"))

        return {
            "status": "ready",
            "database": "connected"
        }

    except Exception as exc:

        logger.exception(
            "Database readiness check failed"
        )

        raise HTTPException(
            status_code=503,
            detail="Database is unavailable"
        ) from exc