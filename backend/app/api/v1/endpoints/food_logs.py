from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_, select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models import FoodItem, User, FoodLog
from app.schemas.food_log import FoodLogCreate, FoodLogResponse, FoodLogUpdate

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

    result = await db.execute(
        select(FoodLog)
        .options(selectinload(FoodLog.food_item))
        .where(FoodLog.id == new_foodlog.id)
    )
    return result.scalar_one()


@router.get("/", response_model=list[FoodLogResponse])
async def read_logs(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[FoodLog]:
    query = (
        select(FoodLog)
        .options(selectinload(FoodLog.food_item))
        .where(FoodLog.user_id == current_user.id)
        .order_by(FoodLog.logged_at.desc())
    )
    result = await db.execute(query)
    return list(result.scalars().all())


@router.patch("/{food_log_id}", response_model=FoodLogResponse)
async def update_log(
    food_log_id: int,
    log_in: FoodLogUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FoodLog:
    result = await db.execute(
        select(FoodLog).where(FoodLog.id == food_log_id)
    )

    log = result.scalar_one_or_none()
    if not log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Food log not found",
        )
    if log.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to edit this log entry",
        )

    update_data = log_in.model_dump(exclude_unset = True)
    for field, value in update_data.items():
        setattr(log, field, value)

    await db.commit()

    result = await db.execute(
        select(FoodLog)
        .options(selectinload(FoodLog.food_item))
        .where(FoodLog.id == log.id)
    )
    return result.scalar_one()


@router.delete("/{food_log_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_log(
    food_log_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    result = await db.execute(
        select(FoodLog).where(FoodLog.id == food_log_id)
    )

    log = result.scalar_one_or_none()
    if not log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Food log not found",
        )
    if log.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to delete this log entry",
        )

    await db.delete(log)
    await db.commit()

