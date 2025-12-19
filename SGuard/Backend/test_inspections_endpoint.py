"""
Test script to verify the /storage-guard/my-inspections endpoint
"""
import requests
import sys

# Your farmer ID
FARMER_ID = "f3fe94cf-e2a1-48c5-b7d8-219072caf172"
API_BASE = "http://localhost:8000"

def test_my_inspections():
    """Test the my-inspections endpoint"""
    
    print("🔍 Testing /storage-guard/my-inspections endpoint...")
    print(f"   Farmer ID: {FARMER_ID}")
    print(f"   API Base: {API_BASE}")
    print()
    
    try:
        url = f"{API_BASE}/storage-guard/my-inspections?farmer_id={FARMER_ID}"
        print(f"📡 Making request to: {url}")
        
        response = requests.get(url, timeout=10)
        
        print(f"✅ Status Code: {response.status_code}")
        
        if response.ok:
            data = response.json()
            print(f"✅ Response received successfully!")
            print(f"   Inspections: {data.get('total', 0)}")
            print(f"   Pending: {data.get('pending_count', 0)}")
            print(f"   Confirmed: {data.get('confirmed_count', 0)}")
            print(f"   Completed: {data.get('completed_count', 0)}")
            
            if data.get('inspections'):
                print(f"\n📋 Found {len(data['inspections'])} inspections:")
                for insp in data['inspections'][:3]:  # Show first 3
                    print(f"   • ID: {insp.get('id')}")
                    print(f"     Status: {insp.get('status')}")
                    print(f"     Date: {insp.get('requested_date')}")
            else:
                print("\n   ℹ️  No inspections found for this farmer")
        else:
            print(f"❌ Error: {response.status_code}")
            print(f"   Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection Error!")
        print("   • Is the backend server running?")
        print("   • Try: uvicorn app.main:app --reload")
        sys.exit(1)
        
    except requests.exceptions.Timeout:
        print("❌ Request Timeout!")
        print("   The server took too long to respond")
        sys.exit(1)
        
    except Exception as e:
        print(f"❌ Unexpected Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    test_my_inspections()
