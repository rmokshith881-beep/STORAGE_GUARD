"""
Test Storage Guard API endpoints
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import requests
from uuid import UUID

API_BASE = "http://localhost:8000"

# Use a test farmer ID - make sure this exists in your database
TEST_FARMER_ID = "8864c15a-fe4c-46c1-87c2-79cdc67359fc"

def test_endpoints():
    """Test the two problematic endpoints"""
    
    print("🧪 Testing Storage Guard API Endpoints\n")
    print(f"API Base: {API_BASE}")
    print(f"Test Farmer ID: {TEST_FARMER_ID}\n")
    
    # Test 1: Farmer Dashboard
    print("1️⃣ Testing /storage-guard/farmer-dashboard")
    try:
        url = f"{API_BASE}/storage-guard/farmer-dashboard?farmer_id={TEST_FARMER_ID}"
        print(f"   URL: {url}")
        response = requests.get(url, timeout=10)
        print(f"   Status: {response.status_code}")
        
        if response.ok:
            data = response.json()
            print(f"   ✅ Response received successfully")
            print(f"   Keys: {list(data.keys())}")
            if 'summary' in data:
                print(f"   Summary: {data['summary']}")
        else:
            print(f"   ❌ Error: {response.status_code}")
            print(f"   Response: {response.text[:500]}")
    except requests.exceptions.ConnectionError:
        print("   ❌ Cannot connect to API - is the backend running?")
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
    
    print()
    
    # Test 2: My Inspections
    print("2️⃣ Testing /storage-guard/my-inspections")
    try:
        url = f"{API_BASE}/storage-guard/my-inspections?farmer_id={TEST_FARMER_ID}"
        print(f"   URL: {url}")
        response = requests.get(url, timeout=10)
        print(f"   Status: {response.status_code}")
        
        if response.ok:
            data = response.json()
            print(f"   ✅ Response received successfully")
            print(f"   Keys: {list(data.keys())}")
            if 'inspections' in data:
                print(f"   Inspections count: {len(data['inspections'])}")
        else:
            print(f"   ❌ Error: {response.status_code}")
            print(f"   Response: {response.text[:500]}")
    except requests.exceptions.ConnectionError:
        print("   ❌ Cannot connect to API - is the backend running?")
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
    
    print("\n✅ Tests completed!")

if __name__ == "__main__":
    test_endpoints()
