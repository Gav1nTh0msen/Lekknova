from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from app.schemas.food_item import FoodItemResponse 


class FoodLogBase(BaseModel):
    servings_logged: float
    meal_type: str = "general"
    notes: str | None = None


class FoodLogCreate(FoodLogBase):
    food_item_id: int


class FoodLogUpdate(BaseModel):
    servings_logged: float | None = Field(default=None, gt=0)
    meal_type: str | None = Field(default=None, min_length=1, max_length=50)
    notes: str | None = Field(default=None, max_length=500)


class FoodLogResponse(FoodLogBase):
    id: int
    user_id: int
    food_item_id: int
    logged_at: datetime
    food_item: FoodItemResponse

    model_config = ConfigDict(from_attributes=True)
