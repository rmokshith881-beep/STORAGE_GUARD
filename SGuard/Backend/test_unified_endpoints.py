"""
Test script for unified admin endpoints
Tests the new consolidated approve/reject/verify endpoints
"""
import requests
import json

API_BASE = "http://localhost:8000"

# You need to get an admin token first
# Replace this with your actual admin token
ADMIN_TOKEN = "YOUR_ADMIN_TOKEN_HERE"

headers = {
    "Authorization": f"Bearer {ADMIN_TOKEN}",
    "Content-Type": "application/json"
}

def test_unified_endpoints():
    """Test the new unified endpoints"""
    
    print("="*70)
    print("🧪 TESTING UNIFIED ADMIN ENDPOINTS")
    print("="*70)
    
    # Test data - Replace with actual UUIDs from your database
    test_cases = [
        {
            "user_type": "farmer",
            "user_id": "REPLACE_WITH_ACTUAL_FARMER_UUID",
            "action": "approve"
        },
        {
            "user_type": "vendor",
            "user_id": "47ac92a5-5be0-4089-956b-18b6509cec58",  # Your existing vendor
            "action": "approve"
        },
        {
            "user_type": "buyer",
            "user_id": "REPLACE_WITH_ACTUAL_BUYER_UUID",
            "action": "verify"
        },
        {
            "user_type": "agri-copilot",
            "user_id": "REPLACE_WITH_ACTUAL_COPILOT_UUID",
            "action": "approve"
        }
    ]
    
    for test in test_cases:
        user_type = test["user_type"]
        user_id = test["user_id"]
        action = test["action"]
        
        if "REPLACE_WITH" in user_id:
            print(f"\n⏭️  Skipping {user_type} - No UUID provided")
            continue
        
        print(f"\n{'='*70}")
        print(f"📝 Testing: {action.upper()} {user_type}")
        print(f"   User ID: {user_id}")
        print(f"{'='*70}")
        
        # Build endpoint URL
        endpoint = f"{API_BASE}/admin/users/{user_type}/{user_id}/{action}"
        
        try:
            # Make request
            if action == "reject":
                response = requests.post(
                    endpoint,
                    headers=headers,
                    json={"reason": "Test rejection from unified endpoint"}
                )
            else:
                response = requests.post(endpoint, headers=headers)
            
            # Print results
            print(f"\n📡 Request: POST {endpoint}")
            print(f"🔢 Status Code: {response.status_code}")
            
            if response.status_code == 200:
                print(f"✅ SUCCESS!")
                data = response.json()
                print(f"📦 Response: {json.dumps(data, indent=2)}")
            else:
                print(f"❌ FAILED!")
                print(f"📦 Response: {response.text}")
        
        except Exception as e:
            print(f"💥 ERROR: {str(e)}")
    
    print(f"\n{'='*70}")
    print("🏁 TESTING COMPLETE")
    print("="*70)


def test_backend_compatibility():
    """Test that old endpoints still work (backward compatibility)"""
    
    print("\n" + "="*70)
    print("🔄 TESTING BACKWARD COMPATIBILITY")
    print("="*70)
    
    # Test old endpoint format
    vendor_id = "47ac92a5-5be0-4089-956b-18b6509cec58"
    
    print(f"\n📝 Testing OLD endpoint: /admin/approve/vendor/{vendor_id}")
    
    try:
        response = requests.post(
            f"{API_BASE}/admin/approve/vendor/{vendor_id}",
            headers=headers
        )
        
        print(f"🔢 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print(f"✅ OLD ENDPOINT STILL WORKS!")
            print(f"📦 Response: {json.dumps(response.json(), indent=2)}")
        else:
            print(f"⚠️  Old endpoint returned: {response.status_code}")
            print(f"📦 Response: {response.text}")
    
    except Exception as e:
        print(f"💥 ERROR: {str(e)}")


def get_admin_token():
    """Helper to get admin token by logging in"""
    
    print("\n" + "="*70)
    print("🔐 GETTING ADMIN TOKEN")
    print("="*70)
    
    # Replace with your admin credentials
    login_data = {
        "email": "nbnaik@kisaanparivar.com",
        "password": "Nbnaik@1234"
    }
    
    try:
        response = requests.post(
            f"{API_BASE}/admin/auth/login",
            json=login_data
        )
        
        if response.status_code == 200:
            data = response.json()
            token = data.get("access_token")
            print(f"✅ Login successful!")
            print(f"🎟️  Token: {token[:50]}...")
            return token
        else:
            print(f"❌ Login failed: {response.status_code}")
            print(f"📦 Response: {response.text}")
            return None
    
    except Exception as e:
        print(f"💥 ERROR: {str(e)}")
        return None


if __name__ == "__main__":
    print("\n🚀 UNIFIED ADMIN ENDPOINTS TEST SUITE\n")
    
    # Step 1: Get admin token
    token = get_admin_token()
    
    if token:
        # Update headers with valid token
        headers["Authorization"] = f"Bearer {token}"
        
        # Step 2: Test unified endpoints
        test_unified_endpoints()
        
        # Step 3: Test backward compatibility
        test_backend_compatibility()
    else:
        print("\n❌ Cannot proceed without admin token")
        print("💡 Update the login credentials in get_admin_token() function")
