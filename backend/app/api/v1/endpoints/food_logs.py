from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models import FoodItem, User, FoodLog
from app.schemas.food_log import FoodLogCreate, FoodLogResponse

router = APIRouter()


@router.post("/", response_model=FoodLogResponse, status_code=status.HTTP_201_CREATED)
async def log_food(
    log_in: FoodLogCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FoodLog:
    result = await db.execute(
        select(FoodItem).where(
            FoodItem.id == log_in.food_item_id,
            FoodItem.is_archived.is_(False),
            or_(FoodItem.user_id.is_(None), FoodItem.user_id == current_user.id),
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Could not find a valid food item",
        )

    new_foodlog = FoodLog(
        **log_in.model_dump(),
        user_id=current_user.id,
        logged_at=datetime.now(timezone.utc),
    )

    db.add(new_foodlog)
    await db.commit()
    await db.refresh(new_foodlog)
    return new_foodlog


@router.get("/", response_model=list[FoodLogResponse])
async def read_food_logs(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[FoodLog]:
    query = (
        select(FoodLog)
        .where(FoodLog.user_id == current_user.id)
        .order_by(FoodLog.logged_at.desc())
    )
    result = await db.execute(query)
    return list(result.scalars().all())
