#!/usr/bin/env python3
"""
Simple Repair Cost API Client for Property Inspection Integration
"""

import requests
from typing import List, Dict, Optional, Any

class RepairCostClient:
    """
    Lightweight client for the Home Repair Cost API.
    Perfect for integration with Property Inspection Analyzer.
    """
    
    def __init__(self, api_key: str, base_url: str = "http://localhost:8000"):
        """Initialize the client with API key and base URL"""
        self.base_url = base_url.rstrip('/')
        self.headers = {"X-API-Key": api_key}
    
    def get_repair_cost(self, repair_type: str, zip_code: str, scope: str = "average") -> Optional[Dict[str, Any]]:
        """
        Get cost estimate for a single repair.
        
        Args:
            repair_type: Type of repair (e.g., 'electrical_panel_replacement')
            zip_code: 5-digit zip code (e.g., '90210')
            scope: 'minimal', 'average', or 'comprehensive'
        
        Returns:
            Dict with cost estimate or None if error
        """
        url = f"{self.base_url}/api/v1/repair-cost/{repair_type}"
        params = {"zip_code": zip_code, "scope": scope}
        
        try:
            response = requests.get(url, params=params, headers=self.headers, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error getting repair cost for {repair_type}: {e}")
            return None
    
    def get_multiple_repair_costs(self, repairs: List[str], zip_code: str, scope: str = "average") -> List[Dict[str, Any]]:
        """
        Get cost estimates for multiple repairs efficiently.
        
        Args:
            repairs: List of repair types
            zip_code: 5-digit zip code  
            scope: 'minimal', 'average', or 'comprehensive'
        
        Returns:
            List of cost estimate dictionaries
        """
        url = f"{self.base_url}/api/v1/repair-cost/batch"
        data = {"repairs": repairs, "zip_code": zip_code, "scope": scope}
        
        try:
            response = requests.post(url, json=data, headers=self.headers, timeout=15)
            response.raise_for_status()
            result = response.json()
            return result.get("estimates", [])
        except requests.RequestException as e:
            print(f"Error getting batch repair costs: {e}")
            return []
    
    def get_available_repairs(self, category: Optional[str] = None) -> List[str]:
        """
        Get list of available repair types.
        
        Args:
            category: Optional category filter (e.g., 'Electrical', 'Plumbing')
        
        Returns:
            List of repair type strings
        """
        url = f"{self.base_url}/api/v1/repair-types"
        params = {"category": category} if category else {}
        
        try:
            response = requests.get(url, params=params, headers=self.headers, timeout=10)
            response.raise_for_status()
            result = response.json()
            return [repair["repair_type"] for repair in result.get("repair_types", [])]
        except requests.RequestException as e:
            print(f"Error getting repair types: {e}")
            return []
    
    def extract_cost_summary(self, estimate: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract key cost information for easy integration.
        
        Args:
            estimate: Full cost estimate from API
        
        Returns:
            Simplified cost summary
        """
        if not estimate:
            return {}
        
        cost_est = estimate.get("cost_estimate", {})
        details = estimate.get("details", {})
        location = estimate.get("location", {})
        
        return {
            "repair_type": estimate.get("repair_type", ""),
            "region": location.get("region", ""),
            "zip_code": location.get("zip_code", ""),
            "cost_multiplier": location.get("cost_multiplier", 1.0),
            "low_cost": cost_est.get("low", 0),
            "average_cost": cost_est.get("average", 0),
            "high_cost": cost_est.get("high", 0),
            "national_base": cost_est.get("national_base", 0),
            "labor_hours": details.get("labor_hours", ""),
            "permit_required": details.get("permit_required", False),
            "urgency_level": details.get("urgency_level", ""),
            "description": details.get("description", "")
        }

# Convenience functions for quick integration
def create_api_client(api_key: str) -> RepairCostClient:
    """Create a new API client instance"""
    return RepairCostClient(api_key)

def estimate_repair_cost(api_key: str, repair_type: str, zip_code: str, scope: str = "average") -> Optional[int]:
    """
    Quick function to get just the average repair cost.
    
    Returns:
        Average cost as integer or None if error
    """
    client = RepairCostClient(api_key)
    estimate = client.get_repair_cost(repair_type, zip_code, scope)
    if estimate and "cost_estimate" in estimate:
        return estimate["cost_estimate"].get("average", 0)
    return None

# Example usage and testing
if __name__ == "__main__":
    # Example: How you might use this in your Property Inspection Analyzer
    
    # Step 1: Create client (you'd get this from your API key creation)
    API_KEY = "rca_xFlrfeSEt1B51jvli7AHLKJGjLdjPMT5"  # Use the key from the demo
    client = RepairCostClient(API_KEY)
    
    # Step 2: Example property inspection findings
    property_issues = [
        "electrical_panel_replacement",
        "roof_leak_repair", 
        "water_heater_replacement",
        "hvac_duct_cleaning"
    ]
    
    property_zip = "90210"  # Beverly Hills example
    
    print(f"🏠 Property Inspection Cost Analysis for {property_zip}")
    print("=" * 50)
    
    # Step 3: Get cost estimates for all issues
    estimates = client.get_multiple_repair_costs(property_issues, property_zip, "average")
    
    total_cost = 0
    critical_repairs = []
    
    for estimate in estimates:
        summary = client.extract_cost_summary(estimate)
        cost = summary["average_cost"]
        total_cost += cost
        
        print(f"\n🔧 {summary['repair_type'].replace('_', ' ').title()}")
        print(f"   💰 Cost: ${cost:,} (Range: ${summary['low_cost']:,} - ${summary['high_cost']:,})")
        print(f"   ⏱️  Labor: {summary['labor_hours']} hours")
        print(f"   📋 Permit: {'Required' if summary['permit_required'] else 'Not Required'}")
        print(f"   🚨 Urgency: {summary['urgency_level'].title()}")
        
        if summary['urgency_level'].lower() in ['critical', 'high']:
            critical_repairs.append(summary)
    
    print(f"\n📊 SUMMARY")
    print(f"   Total Estimated Cost: ${total_cost:,}")
    print(f"   Critical/High Priority Repairs: {len(critical_repairs)}")
    print(f"   Regional Multiplier Applied: {estimates[0]['location']['cost_multiplier']}x")
    
    # Step 4: Quick cost lookup example
    quick_cost = estimate_repair_cost(API_KEY, "foundation_crack_repair", "94102")
    if quick_cost:
        print(f"\n💡 Quick Lookup: Foundation repair in SF costs ~${quick_cost:,}")
    
    print(f"\n✅ Integration ready! Use this client in your Property Inspection Analyzer.")