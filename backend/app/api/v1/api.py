from fastapi import APIRouter

from app.api.v1.endpoints import auth, food_items

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(food_items.router, prefix="/food-items", tags=["food-items"])
