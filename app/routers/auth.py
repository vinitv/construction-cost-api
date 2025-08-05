"""Authentication endpoints for API key management."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.models.schemas import APIKeyCreate, APIKeyResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/api/v1/auth", tags=["authentication"])

@router.post("/create-key", response_model=APIKeyResponse)
async def create_api_key(
    request: APIKeyCreate,
    db: Session = Depends(get_db)
):
    """Create a new API key."""
    try:
        api_key_record, api_key = AuthService.create_api_key(db, request.name)
        
        return APIKeyResponse(
            api_key=api_key,
            name=api_key_record.name,
            created_at=api_key_record.created_at,
            rate_limit=api_key_record.rate_limit
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create API key: {str(e)}")

@router.post("/revoke-key")
async def revoke_api_key(
    api_key: str,
    db: Session = Depends(get_db)
):
    """Revoke an existing API key."""
    success = AuthService.revoke_api_key(db, api_key)
    
    if not success:
        raise HTTPException(status_code=404, detail="API key not found")
    
    return {"message": "API key revoked successfully"}