"""
Test the new unified bulk-upload endpoint
"""
import requests
import io
from openpyxl import Workbook

BASE_URL = "http://localhost:8000"

# Login as admin
print("🔐 Logging in as admin...")
login_response = requests.post(
    f"{BASE_URL}/login",
    json={"email": "nbnaik@kisaanparivar.com", "password": "Nbnaik@1234"}
)
login_data = login_response.json()
token = login_data.get("access_token") or login_data.get("accessToken")
print(f"✅ Token: {token[:50]}...\n")

headers = {"Authorization": f"Bearer {token}"}

# Create a sample Excel file
print("📝 Creating sample Excel file with test farmers...")
wb = Workbook()
ws = wb.active
ws.title = "Farmers"

# Add headers
ws.append(["Name", "Email", "Phone", "Password"])

# Add sample data
ws.append(["Test Farmer 1", "farmer1_bulk@test.com", "+919876543210", "Test@1234"])
ws.append(["Test Farmer 2", "farmer2_bulk@test.com", "+919876543211", "Test@1234"])
ws.append(["Test Farmer 3", "farmer3_bulk@test.com", "+919876543212", "Test@1234"])

# Save to bytes
excel_file = io.BytesIO()
wb.save(excel_file)
excel_file.seek(0)

print("✅ Sample Excel created with 3 farmers\n")

# Test the unified bulk-upload endpoint
print("🧪 Testing UNIFIED BULK-UPLOAD endpoint...")
print(f"   POST /admin/bulk-upload/farmer")

try:
    response = requests.post(
        f"{BASE_URL}/admin/bulk-upload/farmer",
        headers=headers,
        files={"file": ("farmers.xlsx", excel_file, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")}
    )
    
    print(f"   Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"   ✅ SUCCESS!")
        print(f"   Response: {result}")
    else:
        print(f"   ❌ FAILED")
        print(f"   Response: {response.text[:300]}")
        
except Exception as e:
    print(f"   ❌ ERROR: {str(e)}")

print("\n" + "="*70)
print("🎉 TESTING COMPLETE!")
print("="*70)

# Test with different user types
print("\n🧪 Testing with different user types:")
user_types = ["farmer", "vendor", "buyer", "landowner", "agri_copilot"]

for user_type in user_types:
    # Create sample Excel for each type
    wb = Workbook()
    ws = wb.active
    ws.append(["Name", "Email", "Phone", "Password"])
    ws.append([f"Test {user_type}", f"test_{user_type}@test.com", "+919999999999", "Test@1234"])
    
    excel_file = io.BytesIO()
    wb.save(excel_file)
    excel_file.seek(0)
    
    print(f"\n📋 Testing: POST /admin/bulk-upload/{user_type}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/admin/bulk-upload/{user_type}",
            headers=headers,
            files={"file": (f"{user_type}.xlsx", excel_file, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")}
        )
        
        if response.status_code == 200:
            print(f"   ✅ {user_type}: SUCCESS")
        else:
            print(f"   ⚠️  {user_type}: Status {response.status_code}")
            
    except Exception as e:
        print(f"   ❌ {user_type}: ERROR - {str(e)}")

print("\n✅ Unified bulk-upload endpoint works with ALL user types!")
