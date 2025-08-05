"""Pydantic models for request/response validation."""

from typing import List, Optional
from pydantic import BaseModel, Field
from datetime import datetime

class LocationInfo(BaseModel):
    """Location information for cost calculation."""
    zip_code: str
    region: str
    cost_multiplier: float

class CostEstimate(BaseModel):
    """Cost estimate breakdown."""
    low: int
    average: int
    high: int
    national_base: int

class RepairDetails(BaseModel):
    """Detailed repair information."""
    labor_hours: str
    materials_cost_percent: int
    permit_required: bool
    urgency_level: str
    description: str

class CostFactors(BaseModel):
    """Factors affecting cost calculation."""
    regional_labor_cost: str
    material_availability: str
    permit_complexity: str

class RepairCostResponse(BaseModel):
    """Complete repair cost response."""
    repair_type: str
    location: LocationInfo
    cost_estimate: CostEstimate
    details: RepairDetails
    factors: CostFactors
    timestamp: datetime

class BatchRepairRequest(BaseModel):
    """Batch repair cost request."""
    repairs: List[str] = Field(..., min_length=1, max_length=10)
    zip_code: str = Field(..., pattern=r'^\d{5}$')
    scope: str = Field(default="average", pattern=r'^(minimal|average|comprehensive)$')

class BatchRepairResponse(BaseModel):
    """Batch repair cost response."""
    estimates: List[RepairCostResponse]
    total_count: int
    timestamp: datetime

class RepairType(BaseModel):
    """Available repair type."""
    repair_type: str
    category: str
    description: str
    average_cost_range: str

class RepairTypesResponse(BaseModel):
    """List of available repair types."""
    repair_types: List[RepairType]
    total_count: int
    categories: List[str]

class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    timestamp: datetime
    database_status: str
    api_version: str

class APIKeyCreate(BaseModel):
    """API key creation request."""
    name: str = Field(..., min_length=1, max_length=100)

class APIKeyResponse(BaseModel):
    """API key creation response."""
    api_key: str
    name: str
    created_at: datetime
    rate_limit: int