from datetime import date
from pydantic import BaseModel


class DailySummaryResponse(BaseModel):
    date: date
    total_calories: float
    total_protein: float
    total_carbs: float
    total_fat: float
    log_count: int
