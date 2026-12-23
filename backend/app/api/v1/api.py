from fastapi import APIRouter

from app.api.v1.endpoints import auth, food_items, food_logs, summary, admin

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(food_items.router, prefix="/food-items", tags=["food-items"])
api_router.include_router(food_logs.router, prefix="/food-logs", tags=["food-logs"])
api_router.include_router(summary.router, prefix="/summary", tags=["summary"]) 
api_router.include_router(admin.router, prefix="/admin", tags=["admin"]) 
