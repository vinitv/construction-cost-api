"""Regional cost multiplier calculations."""

from typing import Dict, Tuple

# Regional multipliers as specified in build.md
REGIONAL_MULTIPLIERS = {
    # Southern California (High Cost)
    "90210": 1.45,  # Beverly Hills
    "90401": 1.40,  # Santa Monica  
    "92660": 1.35,  # Newport Beach
    "91101": 1.30,  # Pasadena
    
    # Central/Inland California (Moderate Cost)
    "92505": 1.20,  # Riverside
    "93101": 1.25,  # Santa Barbara
    "95101": 1.35,  # San Jose
    
    # Northern California (High Cost)
    "94102": 1.50,  # San Francisco
    "94301": 1.45,  # Palo Alto
    
    # Default California
    "default_ca": 1.25
}

# Region names for response
REGION_NAMES = {
    "90210": "Beverly Hills, CA",
    "90401": "Santa Monica, CA",
    "92660": "Newport Beach, CA", 
    "91101": "Pasadena, CA",
    "92505": "Riverside, CA",
    "93101": "Santa Barbara, CA",
    "95101": "San Jose, CA",
    "94102": "San Francisco, CA",
    "94301": "Palo Alto, CA",
}

def get_regional_multiplier(zip_code: str) -> float:
    """Get regional cost multiplier for a zip code."""
    return REGIONAL_MULTIPLIERS.get(zip_code, REGIONAL_MULTIPLIERS["default_ca"])

def get_region_name(zip_code: str) -> str:
    """Get region name for a zip code."""
    return REGION_NAMES.get(zip_code, "California")

def get_cost_factors(zip_code: str) -> Dict[str, str]:
    """Get cost factors based on region."""
    multiplier = get_regional_multiplier(zip_code)
    
    if multiplier >= 1.40:
        return {
            "regional_labor_cost": "Very High",
            "material_availability": "Good",
            "permit_complexity": "High"
        }
    elif multiplier >= 1.30:
        return {
            "regional_labor_cost": "High", 
            "material_availability": "Good",
            "permit_complexity": "Moderate"
        }
    elif multiplier >= 1.20:
        return {
            "regional_labor_cost": "Moderate",
            "material_availability": "Good", 
            "permit_complexity": "Moderate"
        }
    else:
        return {
            "regional_labor_cost": "Low",
            "material_availability": "Excellent",
            "permit_complexity": "Low"
        }