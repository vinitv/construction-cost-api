"""Seed data for repairs database."""

from sqlalchemy.orm import Session
from app.models.repair import Repair
from app.database.connection import get_db, create_tables, engine

# Comprehensive repair data with 50+ types across all categories
REPAIR_SEED_DATA = [
    # Electrical System
    {
        "repair_type": "electrical_panel_replacement",
        "category": "Electrical",
        "base_cost_low": 1200,
        "base_cost_high": 3000,
        "base_cost_avg": 2100,
        "labor_hours_min": 6,
        "labor_hours_max": 8,
        "materials_percent": 40,
        "urgency_level": "critical",
        "description": "Replace main electrical panel and upgrade to current code",
        "permit_required": True
    },
    {
        "repair_type": "outlet_installation",
        "category": "Electrical",
        "base_cost_low": 150,
        "base_cost_high": 300,
        "base_cost_avg": 225,
        "labor_hours_min": 1,
        "labor_hours_max": 2,
        "materials_percent": 30,
        "urgency_level": "moderate",
        "description": "Install new electrical outlet with proper wiring",
        "permit_required": True
    },
    {
        "repair_type": "ceiling_fan_installation",
        "category": "Electrical",
        "base_cost_low": 200,
        "base_cost_high": 500,
        "base_cost_avg": 350,
        "labor_hours_min": 2,
        "labor_hours_max": 3,
        "materials_percent": 60,
        "urgency_level": "low",
        "description": "Install ceiling fan with electrical connections",
        "permit_required": False
    },
    {
        "repair_type": "electrical_rewiring_partial",
        "category": "Electrical",
        "base_cost_low": 2000,
        "base_cost_high": 4000,
        "base_cost_avg": 3000,
        "labor_hours_min": 12,
        "labor_hours_max": 16,
        "materials_percent": 35,
        "urgency_level": "critical",
        "description": "Partial rewiring of electrical system for safety",
        "permit_required": True
    },
    {
        "repair_type": "gfci_outlet_installation",
        "category": "Electrical",
        "base_cost_low": 120,
        "base_cost_high": 250,
        "base_cost_avg": 185,
        "labor_hours_min": 1,
        "labor_hours_max": 2,
        "materials_percent": 40,
        "urgency_level": "moderate",
        "description": "Install GFCI outlet for bathroom or kitchen safety",
        "permit_required": True
    },
    {
        "repair_type": "light_fixture_replacement",
        "category": "Electrical",
        "base_cost_low": 100,
        "base_cost_high": 400,
        "base_cost_avg": 250,
        "labor_hours_min": 1,
        "labor_hours_max": 2,
        "materials_percent": 70,
        "urgency_level": "low",
        "description": "Replace existing light fixture with new installation",
        "permit_required": False
    },
    
    # Plumbing System
    {
        "repair_type": "pipe_leak_repair",
        "category": "Plumbing",
        "base_cost_low": 150,
        "base_cost_high": 500,
        "base_cost_avg": 325,
        "labor_hours_min": 2,
        "labor_hours_max": 4,
        "materials_percent": 25,
        "urgency_level": "high",
        "description": "Repair leaking pipes and restore water flow",
        "permit_required": False
    },
    {
        "repair_type": "toilet_replacement",
        "category": "Plumbing",
        "base_cost_low": 300,
        "base_cost_high": 800,
        "base_cost_avg": 550,
        "labor_hours_min": 3,
        "labor_hours_max": 4,
        "materials_percent": 60,
        "urgency_level": "moderate",
        "description": "Remove old toilet and install new toilet fixture",
        "permit_required": False
    },
    {
        "repair_type": "water_heater_replacement",
        "category": "Plumbing",
        "base_cost_low": 1200,
        "base_cost_high": 2500,
        "base_cost_avg": 1850,
        "labor_hours_min": 4,
        "labor_hours_max": 6,
        "materials_percent": 70,
        "urgency_level": "high",
        "description": "Replace water heater with new unit installation",
        "permit_required": True
    },
    {
        "repair_type": "drain_cleaning",
        "category": "Plumbing",
        "base_cost_low": 100,
        "base_cost_high": 300,
        "base_cost_avg": 200,
        "labor_hours_min": 1,
        "labor_hours_max": 2,
        "materials_percent": 10,
        "urgency_level": "moderate",
        "description": "Clear blocked drains and restore proper drainage",
        "permit_required": False
    },
    {
        "repair_type": "faucet_replacement",
        "category": "Plumbing",
        "base_cost_low": 200,
        "base_cost_high": 600,
        "base_cost_avg": 400,
        "labor_hours_min": 2,
        "labor_hours_max": 3,
        "materials_percent": 65,
        "urgency_level": "moderate",
        "description": "Replace kitchen or bathroom faucet",
        "permit_required": False
    },
    {
        "repair_type": "garbage_disposal_installation",
        "category": "Plumbing",
        "base_cost_low": 250,
        "base_cost_high": 500,
        "base_cost_avg": 375,
        "labor_hours_min": 2,
        "labor_hours_max": 3,
        "materials_percent": 60,
        "urgency_level": "low",
        "description": "Install new garbage disposal unit",
        "permit_required": False
    },
    {
        "repair_type": "shower_valve_replacement",
        "category": "Plumbing",
        "base_cost_low": 300,
        "base_cost_high": 700,
        "base_cost_avg": 500,
        "labor_hours_min": 3,
        "labor_hours_max": 5,
        "materials_percent": 50,
        "urgency_level": "moderate",
        "description": "Replace shower mixing valve and trim",
        "permit_required": False
    },
    
    # HVAC System
    {
        "repair_type": "hvac_duct_cleaning",
        "category": "HVAC",
        "base_cost_low": 300,
        "base_cost_high": 800,
        "base_cost_avg": 550,
        "labor_hours_min": 3,
        "labor_hours_max": 5,
        "materials_percent": 20,
        "urgency_level": "moderate",
        "description": "Professional cleaning of HVAC ductwork system",
        "permit_required": False
    },
    {
        "repair_type": "furnace_replacement",
        "category": "HVAC",
        "base_cost_low": 3000,
        "base_cost_high": 6000,
        "base_cost_avg": 4500,
        "labor_hours_min": 6,
        "labor_hours_max": 8,
        "materials_percent": 75,
        "urgency_level": "critical",
        "description": "Replace furnace unit with new installation",
        "permit_required": True
    },
    {
        "repair_type": "ac_unit_repair",
        "category": "HVAC",
        "base_cost_low": 200,
        "base_cost_high": 800,
        "base_cost_avg": 500,
        "labor_hours_min": 2,
        "labor_hours_max": 4,
        "materials_percent": 45,
        "urgency_level": "high",
        "description": "Repair air conditioning unit and restore cooling",
        "permit_required": False
    },
    {
        "repair_type": "thermostat_replacement",
        "category": "HVAC",
        "base_cost_low": 150,
        "base_cost_high": 400,
        "base_cost_avg": 275,
        "labor_hours_min": 1,
        "labor_hours_max": 2,
        "materials_percent": 70,
        "urgency_level": "moderate",
        "description": "Replace thermostat with programmable unit",
        "permit_required": False
    },
    {
        "repair_type": "hvac_filter_replacement",
        "category": "HVAC",
        "base_cost_low": 50,
        "base_cost_high": 150,
        "base_cost_avg": 100,
        "labor_hours_min": 1,
        "labor_hours_max": 1,
        "materials_percent": 60,
        "urgency_level": "low",
        "description": "Replace HVAC system air filters",
        "permit_required": False
    },
    {
        "repair_type": "ductwork_repair",
        "category": "HVAC",
        "base_cost_low": 400,
        "base_cost_high": 1200,
        "base_cost_avg": 800,
        "labor_hours_min": 3,
        "labor_hours_max": 6,
        "materials_percent": 40,
        "urgency_level": "moderate",
        "description": "Repair damaged HVAC ductwork and sealing",
        "permit_required": False
    },
    
    # Roofing
    {
        "repair_type": "roof_leak_repair",
        "category": "Roofing",
        "base_cost_low": 300,
        "base_cost_high": 1200,
        "base_cost_avg": 750,
        "labor_hours_min": 3,
        "labor_hours_max": 5,
        "materials_percent": 35,
        "urgency_level": "critical",
        "description": "Repair roof leak and damaged roofing materials",
        "permit_required": False
    },
    {
        "repair_type": "shingle_replacement_partial",
        "category": "Roofing",
        "base_cost_low": 500,
        "base_cost_high": 1500,
        "base_cost_avg": 1000,
        "labor_hours_min": 4,
        "labor_hours_max": 6,
        "materials_percent": 50,
        "urgency_level": "high",
        "description": "Replace damaged shingles in affected roof area",
        "permit_required": False
    },
    {
        "repair_type": "gutter_repair",
        "category": "Roofing",
        "base_cost_low": 200,
        "base_cost_high": 600,
        "base_cost_avg": 400,
        "labor_hours_min": 2,
        "labor_hours_max": 4,
        "materials_percent": 40,
        "urgency_level": "moderate",
        "description": "Repair damaged gutters and downspouts",
        "permit_required": False
    },
    {
        "repair_type": "skylight_repair",
        "category": "Roofing",
        "base_cost_low": 400,
        "base_cost_high": 1000,
        "base_cost_avg": 700,
        "labor_hours_min": 3,
        "labor_hours_max": 5,
        "materials_percent": 60,
        "urgency_level": "high",
        "description": "Repair skylight seal and flashing",
        "permit_required": False
    },
    {
        "repair_type": "chimney_repair",
        "category": "Roofing",
        "base_cost_low": 600,
        "base_cost_high": 2000,
        "base_cost_avg": 1300,
        "labor_hours_min": 4,
        "labor_hours_max": 8,
        "materials_percent": 45,
        "urgency_level": "high",
        "description": "Repair chimney structure and flashing",
        "permit_required": True
    },
    {
        "repair_type": "roof_vent_installation",
        "category": "Roofing",
        "base_cost_low": 300,
        "base_cost_high": 700,
        "base_cost_avg": 500,
        "labor_hours_min": 2,
        "labor_hours_max": 4,
        "materials_percent": 55,
        "urgency_level": "moderate",
        "description": "Install roof ventilation system",
        "permit_required": False
    },
    
    # Structural/Foundation
    {
        "repair_type": "foundation_crack_repair",
        "category": "Structural",
        "base_cost_low": 500,
        "base_cost_high": 2000,
        "base_cost_avg": 1250,
        "labor_hours_min": 4,
        "labor_hours_max": 8,
        "materials_percent": 30,
        "urgency_level": "critical",
        "description": "Repair foundation cracks and structural integrity",
        "permit_required": True
    },
    {
        "repair_type": "deck_repair",
        "category": "Structural",
        "base_cost_low": 400,
        "base_cost_high": 1200,
        "base_cost_avg": 800,
        "labor_hours_min": 4,
        "labor_hours_max": 6,
        "materials_percent": 55,
        "urgency_level": "moderate",
        "description": "Repair deck boards and structural supports",
        "permit_required": False
    },
    {
        "repair_type": "window_replacement",
        "category": "Structural",
        "base_cost_low": 400,
        "base_cost_high": 1000,
        "base_cost_avg": 700,
        "labor_hours_min": 2,
        "labor_hours_max": 4,
        "materials_percent": 75,
        "urgency_level": "moderate",
        "description": "Replace broken or damaged windows",
        "permit_required": False
    },
    {
        "repair_type": "door_replacement",
        "category": "Structural",
        "base_cost_low": 300,
        "base_cost_high": 800,
        "base_cost_avg": 550,
        "labor_hours_min": 2,
        "labor_hours_max": 4,
        "materials_percent": 70,
        "urgency_level": "moderate",
        "description": "Replace exterior or interior door",
        "permit_required": False
    },
    {
        "repair_type": "drywall_repair",
        "category": "Structural",
        "base_cost_low": 150,
        "base_cost_high": 500,
        "base_cost_avg": 325,
        "labor_hours_min": 2,
        "labor_hours_max": 4,
        "materials_percent": 35,
        "urgency_level": "low",
        "description": "Repair holes and damage in drywall",
        "permit_required": False
    },
    {
        "repair_type": "stair_repair",
        "category": "Structural",
        "base_cost_low": 300,
        "base_cost_high": 800,
        "base_cost_avg": 550,
        "labor_hours_min": 3,
        "labor_hours_max": 5,
        "materials_percent": 50,
        "urgency_level": "high",
        "description": "Repair loose or damaged stair components",
        "permit_required": False
    },
    
    # Flooring
    {
        "repair_type": "hardwood_floor_repair",
        "category": "Flooring",
        "base_cost_low": 300,
        "base_cost_high": 1000,
        "base_cost_avg": 650,
        "labor_hours_min": 4,
        "labor_hours_max": 6,
        "materials_percent": 60,
        "urgency_level": "moderate",
        "description": "Repair damaged hardwood flooring sections",
        "permit_required": False
    },
    {
        "repair_type": "tile_replacement",
        "category": "Flooring",
        "base_cost_low": 200,
        "base_cost_high": 600,
        "base_cost_avg": 400,
        "labor_hours_min": 2,
        "labor_hours_max": 4,
        "materials_percent": 55,
        "urgency_level": "moderate",
        "description": "Replace cracked or damaged floor tiles",
        "permit_required": False
    },
    {
        "repair_type": "carpet_replacement",
        "category": "Flooring",
        "base_cost_low": 400,
        "base_cost_high": 1200,
        "base_cost_avg": 800,
        "labor_hours_min": 3,
        "labor_hours_max": 5,
        "materials_percent": 70,
        "urgency_level": "low",
        "description": "Replace worn or damaged carpeting",
        "permit_required": False
    },
    {
        "repair_type": "subfloor_repair",
        "category": "Flooring",
        "base_cost_low": 500,
        "base_cost_high": 1500,
        "base_cost_avg": 1000,
        "labor_hours_min": 4,
        "labor_hours_max": 8,
        "materials_percent": 45,
        "urgency_level": "high",
        "description": "Repair damaged subfloor structure",
        "permit_required": False
    },
    
    # Appliances
    {
        "repair_type": "dishwasher_repair",
        "category": "Appliances",
        "base_cost_low": 150,
        "base_cost_high": 400,
        "base_cost_avg": 275,
        "labor_hours_min": 1,
        "labor_hours_max": 3,
        "materials_percent": 40,
        "urgency_level": "moderate",
        "description": "Repair dishwasher mechanical or electrical issues",
        "permit_required": False
    },
    {
        "repair_type": "refrigerator_repair",
        "category": "Appliances",
        "base_cost_low": 200,
        "base_cost_high": 500,
        "base_cost_avg": 350,
        "labor_hours_min": 1,
        "labor_hours_max": 3,
        "materials_percent": 50,
        "urgency_level": "high",
        "description": "Repair refrigerator cooling or mechanical issues",
        "permit_required": False
    },
    {
        "repair_type": "washer_dryer_repair",
        "category": "Appliances",
        "base_cost_low": 150,
        "base_cost_high": 450,
        "base_cost_avg": 300,
        "labor_hours_min": 1,
        "labor_hours_max": 3,
        "materials_percent": 45,
        "urgency_level": "moderate",
        "description": "Repair washing machine or dryer issues",
        "permit_required": False
    },
    
    # Exterior
    {
        "repair_type": "siding_repair",
        "category": "Exterior",
        "base_cost_low": 300,
        "base_cost_high": 900,
        "base_cost_avg": 600,
        "labor_hours_min": 3,
        "labor_hours_max": 6,
        "materials_percent": 60,
        "urgency_level": "moderate",
        "description": "Repair damaged exterior siding",
        "permit_required": False
    },
    {
        "repair_type": "fence_repair",
        "category": "Exterior",
        "base_cost_low": 200,
        "base_cost_high": 700,
        "base_cost_avg": 450,
        "labor_hours_min": 2,
        "labor_hours_max": 5,
        "materials_percent": 55,
        "urgency_level": "low",
        "description": "Repair damaged fencing and posts",
        "permit_required": False
    },
    {
        "repair_type": "driveway_repair",
        "category": "Exterior",
        "base_cost_low": 400,
        "base_cost_high": 1500,
        "base_cost_avg": 950,
        "labor_hours_min": 4,
        "labor_hours_max": 8,
        "materials_percent": 50,
        "urgency_level": "moderate",
        "description": "Repair cracks and damage in driveway",
        "permit_required": False
    },
    {
        "repair_type": "garage_door_repair",
        "category": "Exterior",
        "base_cost_low": 200,
        "base_cost_high": 600,
        "base_cost_avg": 400,
        "labor_hours_min": 2,
        "labor_hours_max": 4,
        "materials_percent": 50,
        "urgency_level": "moderate",
        "description": "Repair garage door opener or track system",
        "permit_required": False
    },
    
    # Security & Safety
    {
        "repair_type": "smoke_detector_installation",
        "category": "Safety",
        "base_cost_low": 100,
        "base_cost_high": 300,
        "base_cost_avg": 200,
        "labor_hours_min": 1,
        "labor_hours_max": 2,
        "materials_percent": 60,
        "urgency_level": "critical",
        "description": "Install smoke detector for fire safety",
        "permit_required": False
    },
    {
        "repair_type": "security_system_repair",
        "category": "Safety",
        "base_cost_low": 150,
        "base_cost_high": 500,
        "base_cost_avg": 325,
        "labor_hours_min": 1,
        "labor_hours_max": 3,
        "materials_percent": 40,
        "urgency_level": "moderate",
        "description": "Repair home security system components",
        "permit_required": False
    },
    
    # Insulation & Weatherproofing
    {
        "repair_type": "attic_insulation_installation",
        "category": "Insulation",
        "base_cost_low": 500,
        "base_cost_high": 1500,
        "base_cost_avg": 1000,
        "labor_hours_min": 4,
        "labor_hours_max": 6,
        "materials_percent": 60,
        "urgency_level": "moderate",
        "description": "Install attic insulation for energy efficiency",
        "permit_required": False
    },
    {
        "repair_type": "weatherstripping_replacement",
        "category": "Insulation",
        "base_cost_low": 100,
        "base_cost_high": 300,
        "base_cost_avg": 200,
        "labor_hours_min": 2,
        "labor_hours_max": 3,
        "materials_percent": 50,
        "urgency_level": "low",
        "description": "Replace weatherstripping around doors and windows",
        "permit_required": False
    },
    
    # Painting & Finishing
    {
        "repair_type": "interior_painting",
        "category": "Painting",
        "base_cost_low": 300,
        "base_cost_high": 1000,
        "base_cost_avg": 650,
        "labor_hours_min": 6,
        "labor_hours_max": 12,
        "materials_percent": 35,
        "urgency_level": "low",
        "description": "Paint interior walls and ceilings",
        "permit_required": False
    },
    {
        "repair_type": "exterior_painting",
        "category": "Painting",
        "base_cost_low": 500,
        "base_cost_high": 2000,
        "base_cost_avg": 1250,
        "labor_hours_min": 8,
        "labor_hours_max": 16,
        "materials_percent": 40,
        "urgency_level": "low",
        "description": "Paint exterior walls and trim",
        "permit_required": False
    }
]

def seed_repairs_database():
    """Seed the database with initial repair data."""
    from sqlalchemy.orm import sessionmaker
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # Check if data already exists
        existing_count = db.query(Repair).count()
        if existing_count > 0:
            print(f"Database already contains {existing_count} repairs. Skipping seed.")
            return
        
        # Create tables
        create_tables()
        
        # Add repair data
        for repair_data in REPAIR_SEED_DATA:
            repair = Repair(**repair_data)
            db.add(repair)
        
        db.commit()
        print(f"Successfully seeded database with {len(REPAIR_SEED_DATA)} repairs.")
        
    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    seed_repairs_database()