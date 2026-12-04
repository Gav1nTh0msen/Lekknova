from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, field_validator


class FoodItemBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    brand: str | None = Field(default=None, max_length=100)
    food_type: str = Field(default="general", min_length=1, max_length=50)

    serving_size: float = Field(default=1.0, gt=0)
    serving_unit: str = Field(default="serving", min_length=1, max_length=30)

    calories: float = Field(..., ge=0)
    protein: float = Field(default=0.0, ge=0)
    carbs: float = Field(default=0.0, ge=0)
    fat: float = Field(default=0.0, ge=0)

    @field_validator("name", "serving_unit", "food_type")
    @classmethod
    def strip_whitespace(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field cannot be blank or whitespace only")
        return cleaned

    @field_validator("brand")
    @classmethod
    def strip_optional_brand(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None


class FoodItemCreate(FoodItemBase):
    pass


class FoodItemUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    brand: str | None = Field(default=None, max_length=100)
    food_type: str | None = Field(default=None, min_length=1, max_length=50)
    serving_size: float | None = Field(default=None, gt=0)
    serving_unit: str | None = Field(default=None, min_length=1, max_length=30)
    calories: float | None = Field(default=None, ge=0)
    protein: float | None = Field(default=None, ge=0)
    carbs: float | None = Field(default=None, ge=0)
    fat: float | None = Field(default=None, ge=0)


class FoodItemResponse(FoodItemBase):
    id: int
    user_id: int | None
    is_archived: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
