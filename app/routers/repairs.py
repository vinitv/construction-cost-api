"""Repair cost estimation endpoints."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Header, Query
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.models.schemas import (
    RepairCostResponse, BatchRepairRequest, BatchRepairResponse,
    RepairTypesResponse, RepairType
)
from app.services.cost_calculator import CostCalculatorService
from app.services.auth_service import AuthService
from datetime import datetime
import re

router = APIRouter(prefix="/api/v1", tags=["repairs"])

async def verify_api_key(
    x_api_key: str = Header(..., description="API key for authentication"),
    db: Session = Depends(get_db)
):
    """Verify API key from header."""
    api_key_record = AuthService.validate_api_key(db, x_api_key)
    if not api_key_record:
        raise HTTPException(status_code=401, detail="Invalid API key")
    
    # Check rate limit
    if not AuthService.check_rate_limit(db, api_key_record):
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
    
    return api_key_record

def validate_zip_code(zip_code: str) -> str:
    """Validate zip code format."""
    if not re.match(r'^\d{5}$', zip_code):
        raise HTTPException(status_code=400, detail="Invalid zip code format. Must be 5 digits.")
    return zip_code

def validate_scope(scope: str) -> str:
    """Validate scope parameter."""
    valid_scopes = ["minimal", "average", "comprehensive"]
    if scope not in valid_scopes:
        raise HTTPException(
            status_code=400, 
            detail=f"Invalid scope. Must be one of: {', '.join(valid_scopes)}"
        )
    return scope

@router.get("/repair-cost/{repair_type}", response_model=RepairCostResponse)
async def get_repair_cost(
    repair_type: str,
    zip_code: str = Query(..., description="5-digit zip code"),
    scope: str = Query("average", description="Scope: minimal, average, or comprehensive"),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Get cost estimate for a specific repair type."""
    
    # Validate inputs
    zip_code = validate_zip_code(zip_code)
    scope = validate_scope(scope)
    
    # Calculate cost
    cost_estimate = CostCalculatorService.calculate_repair_cost(
        db, repair_type, zip_code, scope
    )
    
    if not cost_estimate:
        raise HTTPException(
            status_code=404, 
            detail=f"Repair type '{repair_type}' not found"
        )
    
    return cost_estimate

@router.post("/repair-cost/batch", response_model=BatchRepairResponse)
async def get_batch_repair_costs(
    request: BatchRepairRequest,
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Get cost estimates for multiple repair types."""
    
    # Validate zip code and scope
    validate_zip_code(request.zip_code)
    validate_scope(request.scope)
    
    # Calculate costs for all repair types
    estimates = CostCalculatorService.calculate_batch_repair_costs(
        db, request.repairs, request.zip_code, request.scope
    )
    
    return BatchRepairResponse(
        estimates=estimates,
        total_count=len(estimates),
        timestamp=datetime.utcnow()
    )

@router.get("/repair-types", response_model=RepairTypesResponse)
async def get_repair_types(
    category: Optional[str] = Query(None, description="Filter by category"),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Get list of all available repair types."""
    
    # Get all repair types
    repair_types_data = CostCalculatorService.get_all_repair_types(db)
    
    # Filter by category if specified
    if category:
        repair_types_data = [
            repair for repair in repair_types_data 
            if repair["category"].lower() == category.lower()
        ]
    
    # Convert to Pydantic models
    repair_types = [
        RepairType(**repair_data) for repair_data in repair_types_data
    ]
    
    # Get all categories
    categories = CostCalculatorService.get_repair_categories(db)
    
    return RepairTypesResponse(
        repair_types=repair_types,
        total_count=len(repair_types),
        categories=categories
    )