#!/usr/bin/env python3
"""
Simple Python client to test the Home Repair Cost API
"""

import requests
import json
from typing import List, Dict, Any

class RepairCostAPIClient:
    """Simple client for the Home Repair Cost API"""
    
    def __init__(self, base_url: str = "http://localhost:8000", api_key: str = None):
        self.base_url = base_url
        self.api_key = api_key
        self.headers = {}
        if api_key:
            self.headers["X-API-Key"] = api_key
    
    def create_api_key(self, name: str) -> Dict[str, Any]:
        """Create a new API key"""
        url = f"{self.base_url}/api/v1/auth/create-key"
        data = {"name": name}
        
        try:
            response = requests.post(url, json=data)
            response.raise_for_status()
            result = response.json()
            
            # Store the new API key for future requests
            self.api_key = result["api_key"]
            self.headers["X-API-Key"] = self.api_key
            
            return result
        except requests.RequestException as e:
            print(f"Error creating API key: {e}")
            return {}
    
    def health_check(self) -> Dict[str, Any]:
        """Check API health"""
        url = f"{self.base_url}/api/v1/health"
        
        try:
            response = requests.get(url)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error checking health: {e}")
            return {}
    
    def get_repair_cost(self, repair_type: str, zip_code: str, scope: str = "average") -> Dict[str, Any]:
        """Get cost estimate for a single repair"""
        if not self.api_key:
            print("No API key set. Please create an API key first.")
            return {}
        
        url = f"{self.base_url}/api/v1/repair-cost/{repair_type}"
        params = {"zip_code": zip_code, "scope": scope}
        
        try:
            response = requests.get(url, params=params, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error getting repair cost: {e}")
            return {}
    
    def get_batch_repair_costs(self, repair_types: List[str], zip_code: str, scope: str = "average") -> Dict[str, Any]:
        """Get cost estimates for multiple repairs"""
        if not self.api_key:
            print("No API key set. Please create an API key first.")
            return {}
        
        url = f"{self.base_url}/api/v1/repair-cost/batch"
        data = {
            "repairs": repair_types,
            "zip_code": zip_code, 
            "scope": scope
        }
        
        try:
            response = requests.post(url, json=data, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error getting batch repair costs: {e}")
            return {}
    
    def get_repair_types(self, category: str = None) -> Dict[str, Any]:
        """Get list of available repair types"""
        if not self.api_key:
            print("No API key set. Please create an API key first.")
            return {}
        
        url = f"{self.base_url}/api/v1/repair-types"
        params = {}
        if category:
            params["category"] = category
        
        try:
            response = requests.get(url, params=params, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error getting repair types: {e}")
            return {}

def format_cost_estimate(estimate: Dict[str, Any]) -> str:
    """Format a cost estimate for display"""
    if not estimate:
        return "No estimate available"
    
    repair = estimate.get("repair_type", "Unknown")
    location = estimate.get("location", {})
    costs = estimate.get("cost_estimate", {})
    details = estimate.get("details", {})
    
    return f"""
🔧 Repair: {repair.replace('_', ' ').title()}
📍 Location: {location.get('region', 'Unknown')} (Zip: {location.get('zip_code', 'N/A')})
💰 Cost Estimate:
   • Low: ${costs.get('low', 0):,}
   • Average: ${costs.get('average', 0):,}
   • High: ${costs.get('high', 0):,}
   • National Base: ${costs.get('national_base', 0):,}
⚙️  Details:
   • Labor Hours: {details.get('labor_hours', 'N/A')}
   • Materials: {details.get('materials_cost_percent', 0)}% of cost
   • Permit Required: {'Yes' if details.get('permit_required') else 'No'}
   • Urgency: {details.get('urgency_level', 'N/A').title()}
"""

def main():
    """Main demonstration function"""
    print("🏠 Home Repair Cost API Client Demo\n")
    
    # Initialize client
    client = RepairCostAPIClient()
    
    # Check API health
    print("1️⃣ Checking API Health...")
    health = client.health_check()
    print(f"API Status: {health.get('status', 'Unknown')}")
    print(f"Database Status: {health.get('database_status', 'Unknown')}")
    print(f"API Version: {health.get('api_version', 'Unknown')}\n")
    
    # Create API key
    print("2️⃣ Creating API Key...")
    api_key_info = client.create_api_key("Python Demo Client")
    if api_key_info:
        print(f"✅ API Key Created: {api_key_info['api_key']}")
        print(f"Rate Limit: {api_key_info['rate_limit']} requests/hour\n")
    else:
        print("❌ Failed to create API key")
        return
    
    # Get single repair cost
    print("3️⃣ Getting Single Repair Cost...")
    repair_cost = client.get_repair_cost("electrical_panel_replacement", "90210", "average")
    if repair_cost:
        print(format_cost_estimate(repair_cost))
    else:
        print("❌ Failed to get repair cost\n")
    
    # Get batch repair costs
    print("4️⃣ Getting Batch Repair Costs...")
    batch_repairs = ["electrical_panel_replacement", "water_heater_replacement", "hvac_duct_cleaning"]
    batch_costs = client.get_batch_repair_costs(batch_repairs, "94102", "comprehensive")  # San Francisco
    
    if batch_costs and batch_costs.get("estimates"):
        print(f"📊 Got {len(batch_costs['estimates'])} estimates for San Francisco:")
        for i, estimate in enumerate(batch_costs["estimates"], 1):
            print(f"\n--- Estimate {i} ---")
            print(format_cost_estimate(estimate))
    else:
        print("❌ Failed to get batch repair costs\n")
    
    # Get available repair types
    print("5️⃣ Getting Available Repair Types...")
    repair_types = client.get_repair_types("Electrical")
    if repair_types and repair_types.get("repair_types"):
        print(f"⚡ Found {len(repair_types['repair_types'])} electrical repair types:")
        for repair in repair_types["repair_types"][:5]:  # Show first 5
            print(f"   • {repair['repair_type'].replace('_', ' ').title()}: {repair['average_cost_range']}")
        
        categories = repair_types.get("categories", [])
        print(f"\n📋 Available Categories: {', '.join(categories)}")
    else:
        print("❌ Failed to get repair types\n")
    
    print("\n🎉 Demo completed successfully!")
    print("\n💡 Integration Tips:")
    print("   • Save your API key securely")
    print("   • Use batch requests for multiple repairs")
    print("   • Regional multipliers are automatically applied")
    print("   • Check the /docs endpoint for full API documentation")

if __name__ == "__main__":
    main()