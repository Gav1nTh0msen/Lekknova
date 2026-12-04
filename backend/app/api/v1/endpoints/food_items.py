from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.food_item import FoodItem
from app.models.user import User
from app.schemas.food_item import FoodItemCreate, FoodItemResponse, FoodItemUpdate

router = APIRouter()


@router.post("/", response_model=FoodItemResponse, status_code=status.HTTP_201_CREATED)
async def create_food_item(
    food_in: FoodItemCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FoodItem:
    # Prevent duplicate active foods for this specific user (with same name, brand & unit)
    result = await db.execute(
        select(FoodItem).where(
            FoodItem.user_id == current_user.id,
            FoodItem.is_archived.is_(False),
            FoodItem.name.ilike(food_in.name),
            FoodItem.brand == food_in.brand,
            FoodItem.serving_unit == food_in.serving_unit,
        )
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You already have an active food item with this name, brand, and serving unit",
        )

    new_food = FoodItem(**food_in.model_dump(), user_id=current_user.id)

    db.add(new_food)
    await db.commit()
    await db.refresh(new_food)
    return new_food


@router.get("/", response_model=list[FoodItemResponse])
async def read_food_items(
    search: str | None = Query(default=None, description="Filter foods by name or brand"),
    food_type: str | None = Query(default=None, description="Filter by food_type (e.g. protein, meal)"),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[FoodItem]:
    # Show non-archived global foods (user_id IS NULL) + current user's custom foods
    query = select(FoodItem).where(
        FoodItem.is_archived.is_(False),
        or_(FoodItem.user_id.is_(None), FoodItem.user_id == current_user.id),
    )

    if search:
        pattern = f"%{search.strip()}%"
        query = query.where(
            or_(FoodItem.name.ilike(pattern), FoodItem.brand.ilike(pattern))
        )

    if food_type:
        query = query.where(FoodItem.food_type.ilike(food_type.strip()))

    query = query.order_by(FoodItem.name.asc(), FoodItem.id.asc()).offset(skip).limit(limit)
    result = await db.execute(query)
    return list(result.scalars().all())


@router.get("/{food_item_id}", response_model=FoodItemResponse)
async def read_food_item(
    food_item_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FoodItem:
    result = await db.execute(
        select(FoodItem).where(
            FoodItem.id == food_item_id,
            FoodItem.is_archived.is_(False),
            or_(FoodItem.user_id.is_(None), FoodItem.user_id == current_user.id),
        )
    )
    food = result.scalar_one_or_none()
    if not food:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Food item not found",
        )
    return food


@router.patch("/{food_item_id}", response_model=FoodItemResponse)
async def update_food_item(
    food_item_id: int,
    food_in: FoodItemUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FoodItem:
    result = await db.execute(
        select(FoodItem).where(
            FoodItem.id == food_item_id,
            FoodItem.is_archived.is_(False),
        )
    )
    food = result.scalar_one_or_none()
    if not food:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Food item not found",
        )
    # Only the creator can edit a custom food (global foods have user_id=None)
    if food.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to edit this food item",
        )

    update_data = food_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(food, field, value)

    await db.commit()
    await db.refresh(food)
    return food


@router.delete("/{food_item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def archive_food_item(
    food_item_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    result = await db.execute(
        select(FoodItem).where(
            FoodItem.id == food_item_id,
            FoodItem.is_archived.is_(False),
        )
    )
    food = result.scalar_one_or_none()
    if not food:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Food item not found",
        )
    if food.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to delete this food item",
        )

    # Soft-archive instead of deleting so historical FoodLog entries remain intact
    food.is_archived = True
    await db.commit()
