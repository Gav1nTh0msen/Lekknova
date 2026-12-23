from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.api.v1.api import api_router
from app.db.session import engine, get_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Starting up Lekknova API...")
    yield
    print("Shutting down Lekknova API...")
    await engine.dispose()


app = FastAPI(
    title="Lekknova API",
    description="Backend API for Lekknova",
    version="0.1.0",
    lifespan=lifespan,
)

origins = [
    "http://localhost:3000",  # Next.js / Create React App
    "http://localhost:5173",  # Vite
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/")
async def root():
    return {"message": "Welcome to Lekknova API"}


@app.get("/health", status_code=status.HTTP_200_OK)
async def health_check(db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(text("SELECT 1"))
        result.scalar()
        return {
            "status": "healthy",
            "database": "connected",
            "service": "lekknova-api",
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database service unavailable: {str(e)}",
        )
