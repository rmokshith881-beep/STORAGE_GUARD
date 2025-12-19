"""
Get detailed error from backend
"""
import requests
import json

API_BASE = "http://localhost:8000"

# Login
print("Logging in...")
login_response = requests.post(
    f"{API_BASE}/admin/auth/login",
    json={"email": "nbnaik@kisaanparivar.com", "password": "Nbnaik@1234"}
)
token = login_response.json().get("access_token")
headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

# Get a farmer
farmers = requests.get(f"{API_BASE}/admin/farmers", headers=headers).json()
if farmers:
    farmer_id = farmers[0]["id"]
    print(f"\nTesting with farmer ID: {farmer_id}")
    
    # Try to approve - get full error
    print(f"\nCalling: POST /admin/users/farmer/{farmer_id}/approve")
    response = requests.post(
        f"{API_BASE}/admin/users/farmer/{farmer_id}/approve",
        headers=headers
    )
    
    print(f"\nStatus: {response.status_code}")
    print(f"Headers: {dict(response.headers)}")
    print(f"\nFull Response:")
    try:
        print(json.dumps(response.json(), indent=2))
    except:
        print(response.text)
