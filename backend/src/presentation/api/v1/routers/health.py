from fastapi import APIRouter, Depends, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from src.presentation.api.v1.dependencies.database_dependencies import get_db

router = APIRouter()


@router.get(
    "/health",
    status_code=status.HTTP_200_OK,
)
async def health(db: AsyncSession = Depends(get_db)) -> dict:
    await db.execute(text("SELECT 1"))
    return {"health_status": "Running"}
