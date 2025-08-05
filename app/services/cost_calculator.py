"""Cost calculation service with regional adjustments."""

from typing import Dict, Optional, List
from sqlalchemy.orm import Session
from app.models.repair import Repair
from app.models.schemas import RepairCostResponse, LocationInfo, CostEstimate, RepairDetails, CostFactors
from app.utils.regional import get_regional_multiplier, get_region_name, get_cost_factors
from datetime import datetime

class CostCalculatorService:
    """Service for calculating repair costs with regional adjustments."""
    
    @staticmethod
    def get_repair_by_type(db: Session, repair_type: str) -> Optional[Repair]:
        """Get repair data by repair type."""
        return db.query(Repair).filter(Repair.repair_type == repair_type).first()
    
    @staticmethod
    def calculate_repair_cost(
        db: Session, 
        repair_type: str, 
        zip_code: str, 
        scope: str = "average"
    ) -> Optional[RepairCostResponse]:
        """Calculate repair cost with regional adjustments."""
        
        # Get base repair data
        repair = CostCalculatorService.get_repair_by_type(db, repair_type)
        if not repair:
            return None
        
        # Get regional multiplier
        regional_multiplier = get_regional_multiplier(zip_code)
        region_name = get_region_name(zip_code)
        cost_factors = get_cost_factors(zip_code)
        
        # Apply scope adjustments
        scope_multipliers = {
            "minimal": 0.8,
            "average": 1.0, 
            "comprehensive": 1.3
        }
        scope_multiplier = scope_multipliers.get(scope, 1.0)
        
        # Calculate final costs
        base_low = repair.base_cost_low
        base_avg = repair.base_cost_avg
        base_high = repair.base_cost_high
        
        final_low = int(base_low * regional_multiplier * scope_multiplier)
        final_avg = int(base_avg * regional_multiplier * scope_multiplier)
        final_high = int(base_high * regional_multiplier * scope_multiplier)
        
        # Create response model
        response = RepairCostResponse(
            repair_type=repair_type,
            location=LocationInfo(
                zip_code=zip_code,
                region=region_name,
                cost_multiplier=regional_multiplier
            ),
            cost_estimate=CostEstimate(
                low=final_low,
                average=final_avg,
                high=final_high,
                national_base=base_avg
            ),
            details=RepairDetails(
                labor_hours=f"{repair.labor_hours_min}-{repair.labor_hours_max}",
                materials_cost_percent=int(repair.materials_percent),
                permit_required=repair.permit_required,
                urgency_level=repair.urgency_level,
                description=repair.description
            ),
            factors=CostFactors(
                regional_labor_cost=cost_factors["regional_labor_cost"],
                material_availability=cost_factors["material_availability"],
                permit_complexity=cost_factors["permit_complexity"]
            ),
            timestamp=datetime.utcnow()
        )
        
        return response
    
    @staticmethod
    def calculate_batch_repair_costs(
        db: Session,
        repair_types: List[str],
        zip_code: str,
        scope: str = "average"
    ) -> List[RepairCostResponse]:
        """Calculate costs for multiple repairs."""
        results = []
        
        for repair_type in repair_types:
            cost_estimate = CostCalculatorService.calculate_repair_cost(
                db, repair_type, zip_code, scope
            )
            if cost_estimate:
                results.append(cost_estimate)
        
        return results
    
    @staticmethod
    def get_all_repair_types(db: Session) -> List[Dict]:
        """Get all available repair types."""
        repairs = db.query(Repair).all()
        
        repair_types = []
        for repair in repairs:
            repair_types.append({
                "repair_type": repair.repair_type,
                "category": repair.category,
                "description": repair.description,
                "average_cost_range": f"${repair.base_cost_low}-{repair.base_cost_high}"
            })
        
        return repair_types
    
    @staticmethod
    def get_repair_categories(db: Session) -> List[str]:
        """Get all unique repair categories."""
        categories = db.query(Repair.category).distinct().all()
        return [category[0] for category in categories]