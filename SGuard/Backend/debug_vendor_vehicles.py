"""
Debug Vendor Vehicles Issue
"""

import sys
sys.path.insert(0, '.')

from app.connections.postgres_connection import get_db
from app.schemas import postgres_base as models
from uuid import UUID

USER_ID = "2efc5f08-2b0a-4c9a-822e-14838d3cf5f8"

def debug_vendor_vehicles():
    db = next(get_db())
    
    print("\n" + "="*60)
    print("🔍 DEBUGGING VENDOR VEHICLES")
    print("="*60)
    
    # 1. Check user
    print(f"\n1️⃣ Checking user: {USER_ID}")
    user = db.query(models.User).filter(models.User.id == UUID(USER_ID)).first()
    if user:
        print(f"   ✅ User: {user.full_name} ({user.role})")
    else:
        print(f"   ❌ User not found!")
        return
    
    # 2. Check vendor profile
    print(f"\n2️⃣ Checking vendor profile...")
    vendor = db.query(models.Vendor).filter(models.Vendor.user_id == UUID(USER_ID)).first()
    if vendor:
        print(f"   ✅ Vendor: {vendor.business_name}")
        print(f"   ✅ Vendor ID: {vendor.id}")
    else:
        print(f"   ❌ No vendor profile found!")
        return
    
    # 3. Check vehicles
    print(f"\n3️⃣ Checking vehicles for vendor_id: {vendor.id}")
    vehicles = db.query(models.TransportVehicle).filter(
        models.TransportVehicle.vendor_id == vendor.id
    ).all()
    
    if vehicles:
        print(f"   ✅ Found {len(vehicles)} vehicles:")
        for v in vehicles:
            print(f"      • {v.vehicle_number} - {v.vehicle_type}")
            print(f"        Driver: {v.driver_name} ({v.driver_phone})")
            print(f"        Status: {v.status}")
            print(f"        Capacity: {v.capacity_kg} kg")
    else:
        print(f"   ❌ No vehicles found!")
    
    # 4. Test API endpoint URL
    print(f"\n4️⃣ API Endpoint to use:")
    print(f"   GET http://localhost:8000/storage-guard/vendor-vehicles?vendor_id={vendor.id}")
    
    # 5. Check if frontend might be using wrong vendor_id
    print(f"\n5️⃣ Frontend Debug Info:")
    print(f"   User ID (from session): {USER_ID}")
    print(f"   Vendor ID (should fetch): {vendor.id}")
    print(f"\n   ⚠️ Frontend must call /storage-guard/vendor-profile?user_id={USER_ID}")
    print(f"      This returns vendor_id: {vendor.id}")
    print(f"   ⚠️ Then call /storage-guard/vendor-vehicles?vendor_id={vendor.id}")

if __name__ == "__main__":
    debug_vendor_vehicles()
