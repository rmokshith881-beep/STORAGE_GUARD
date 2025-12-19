import requests
import json

BASE_URL = "http://localhost:8000"

# Login as admin
print("🔐 Logging in as admin...")
login_response = requests.post(
    f"{BASE_URL}/login",
    json={"email": "nbnaik@kisaanparivar.com", "password": "Nbnaik@1234"}
)
login_data = login_response.json()
print(f"Login response: {login_data}")
token = login_data.get("access_token") or login_data.get("accessToken")
if not token:
    print(f"❌ Login failed: {login_data}")
    exit(1)
print(f"✅ Token: {token[:50]}...\n")

headers = {"Authorization": f"Bearer {token}"}

# Get a farmer
print("📋 Getting farmers...")
farmers_response = requests.get(f"{BASE_URL}/admin/farmers", headers=headers)
farmers = farmers_response.json()
if farmers:
    farmer_id = farmers[0]["id"]
    print(f"✅ Testing with farmer: {farmer_id}\n")
    
    # Test approve endpoint
    print(f"🧪 Testing: POST /admin/users/farmer/{farmer_id}/approve")
    response = requests.post(
        f"{BASE_URL}/admin/users/farmer/{farmer_id}/approve",
        headers=headers
    )
    
    print(f"Status: {response.status_code}")
    print(f"Headers: {dict(response.headers)}")
    print(f"Response: {response.text[:500]}")
    
    if response.status_code == 200:
        print("✅ SUCCESS!")
    else:
        print(f"❌ FAILED")
        print("\n🔍 Now check the backend terminal for the actual error!")
