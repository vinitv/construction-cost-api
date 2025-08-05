"""Health check endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.connection import get_db, get_database_type
from app.models.schemas import HealthResponse
from datetime import datetime

router = APIRouter(prefix="/api/v1", tags=["health"])

@router.get("/health", response_model=HealthResponse)
async def health_check(db: Session = Depends(get_db)):
    """Health check endpoint."""
    
    # Test database connection
    try:
        result = db.execute("SELECT 1").scalar()
        database_status = "healthy" if result == 1 else "unhealthy"
    except Exception as e:
        database_status = "unhealthy"
        print(f"Database health check failed: {e}")
    
    return HealthResponse(
        status="healthy" if database_status == "healthy" else "unhealthy",
        timestamp=datetime.utcnow(),
        database_status=database_status,
        api_version="1.0.0"
    )