from fastapi import APIRouter, Depends, Query, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api.deps import get_current_admin, get_db
from app.models import FoodItem, User
from app.schemas.food_item import FoodItemCreate, FoodItemResponse, FoodItemUpdate
from app.schemas.user import UserResponse

router = APIRouter()

@router.post("/food-items", response_model=FoodItemResponse, status_code=status.HTTP_201_CREATED)
async def create_global_food_item(
    food_in: FoodItemCreate,
    db: AsyncSession = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
) -> FoodItem:
    # Prevent duplicate active global foods (same name, brand & unit)
    result = await db.execute(
        select(FoodItem).where(
            FoodItem.user_id.is_(None),
            FoodItem.is_archived.is_(False),
            FoodItem.name.ilike(food_in.name),
            FoodItem.brand == food_in.brand,
            FoodItem.serving_unit == food_in.serving_unit,
        )
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An active global food item with this name, brand, and serving unit already exists",
        )

    new_food = FoodItem(**food_in.model_dump(), user_id=None)

    db.add(new_food)
    await db.commit()
    await db.refresh(new_food)
    return new_food


@router.patch("/food-items/{food_item_id}/approve", response_model=FoodItemResponse)
async def approve_food_item(
    food_item_id: int,
    db: AsyncSession = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
) -> FoodItem:
    result = await db.execute(
        select(FoodItem).where(FoodItem.id == food_item_id)
    )
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Food item not found",
        )

    item.user_id = None
    await db.commit()
    await db.refresh(item)
    return item


@router.patch("/food-items/{food_item_id}", response_model=FoodItemResponse)
async def update_global_food_item(
    food_item_id: int,
    food_in: FoodItemUpdate,
    db: AsyncSession = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
) -> FoodItem:
    result = await db.execute(
        select(FoodItem).where(
            FoodItem.id == food_item_id
        )
    )
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Food item not found",
        )
    update_food = food_in.model_dump(exclude_unset=True)
    for field, value in update_food.items():
        setattr(item, field, value)
    await db.commit()
    await db.refresh(item)
    return item


@router.delete("/food-items/{food_item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def archive_food_item(
    food_item_id: int,
    db: AsyncSession = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
) -> None:
    result = await db.execute(
        select(FoodItem).where(
            FoodItem.id == food_item_id,
            FoodItem.is_archived.is_(False),
        )
    )
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Food item not found",
        )
    
    item.is_archived = True
    await db.commit()


@router.get("/users", response_model=list[UserResponse])
async def list_users(
    email: str | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
) -> list[User]:
    query = select(User)
    if email:
        query = query.where(User.email.ilike(f"%{email}%"))

    result = await db.execute(query)
    return list(result.scalars().all())


@router.patch("/users/{user_id}/status", response_model=UserResponse)
async def update_user_status(
    user_id: int,
    is_active: bool = Query(...),
    db: AsyncSession = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
) -> User:
    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    if user.id == current_admin.id and not is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot deactivate your own admin account",
        )
    user.is_active = is_active
    await db.commit()
    await db.refresh(user)
    return user
