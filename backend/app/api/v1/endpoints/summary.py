from datetime import date, datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models import FoodItem, FoodLog, User
from app.schemas.summary import DailySummaryResponse

router = APIRouter()

@router.get("/", response_model=DailySummaryResponse)
async def get_daily_summary(
    target_date: date | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DailySummaryResponse:
    day = target_date or datetime.now(timezone.utc).date()
    start_of_day = datetime(day.year, day.month, day.day, tzinfo=timezone.utc)
    end_of_day = start_of_day + timedelta(days=1)

    query = (
        select(FoodLog, FoodItem)
        .join(FoodItem, FoodLog.food_item_id == FoodItem.id)
        .where(
            FoodLog.user_id == current_user.id,
            FoodLog.logged_at >= start_of_day,
            FoodLog.logged_at < end_of_day,
        )
    )
    
    result = await db.execute(query)
    rows = result.all()
    total_calories = 0.0
    total_protein = 0.0
    total_carbs = 0.0
    total_fat = 0.0

    for log, item in rows:
        total_calories += item.calories * log.servings_logged
        total_protein += item.protein * log.servings_logged
        total_carbs += item.carbs * log.servings_logged
        total_fat += item.fat * log.servings_logged

    return DailySummaryResponse(
        date=day,
        total_calories=total_calories,
        total_protein=total_protein,
        total_carbs=total_carbs,
        total_fat=total_fat,
        log_count=len(rows),
    )
