"""
Add Test Vehicle for Vendor
============================

Quick script to add a test vehicle for demo purposes.

Run: python add_test_vehicle.py
"""

import requests
import json

API_BASE = "http://localhost:8000"

def add_test_vehicle():
    print("\n" + "="*60)
    print("🚛 ADDING TEST VEHICLE FOR VENDOR")
    print("="*60)
    
    # Method 1: Try to get vendor from database directly
    print("\n📋 Getting vendor from database...")
    try:
        from app.connections.postgres_connection import get_db
        from app.schemas import postgres_base as models
        
        db = next(get_db())
        vendors = db.query(models.Vendor).limit(1).all()
        
        if not vendors:
            print("❌ No vendors found in database. Please create a vendor first.")
            return
        
        vendor = vendors[0]
        vendor_id = str(vendor.id)
        print(f"✅ Found vendor: {vendor.business_name if hasattr(vendor, 'business_name') else vendor_id}")
        print(f"   Vendor ID: {vendor_id}")
        
    except Exception as e:
        print(f"⚠️ Could not query database directly: {e}")
        print("Please provide vendor_id manually or ensure database is accessible")
        return
    
    # Add test vehicles
    test_vehicles = [
        {
            "vendor_id": vendor_id,
            "vehicle_type": "Truck",
            "vehicle_number": "TN-01-AB-1234",
            "driver_name": "Ravi Kumar",
            "driver_phone": "9876543210",
            "capacity_kg": 5000.0
        },
        {
            "vendor_id": vendor_id,
            "vehicle_type": "Mini Truck",
            "vehicle_number": "TN-02-CD-5678",
            "driver_name": "Suresh Babu",
            "driver_phone": "9876543211",
            "capacity_kg": 3000.0
        },
        {
            "vendor_id": vendor_id,
            "vehicle_type": "Pickup",
            "vehicle_number": "TN-03-EF-9012",
            "driver_name": "Mahesh Reddy",
            "driver_phone": "9876543212",
            "capacity_kg": 2000.0
        }
    ]
    
    added_count = 0
    for vehicle_data in test_vehicles:
        print(f"\n🚛 Adding vehicle: {vehicle_data['vehicle_number']}...")
        
        response = requests.post(
            f"{API_BASE}/storage-guard/vendor-vehicles",
            json=vehicle_data
        )
        
        if response.ok:
            result = response.json()
            print(f"✅ Vehicle added: {vehicle_data['vehicle_number']}")
            print(f"   Type: {vehicle_data['vehicle_type']}")
            print(f"   Driver: {vehicle_data['driver_name']} ({vehicle_data['driver_phone']})")
            print(f"   Capacity: {vehicle_data['capacity_kg']} kg")
            added_count += 1
        else:
            error = response.json()
            if "already registered" in error.get('detail', ''):
                print(f"⚠️ Vehicle {vehicle_data['vehicle_number']} already exists")
            else:
                print(f"❌ Failed to add vehicle: {error.get('detail', 'Unknown error')}")
    
    print("\n" + "="*60)
    print(f"✅ COMPLETED! Added {added_count} new vehicles")
    print("="*60)
    
    # Verify vehicles
    print(f"\n🔍 Verifying vehicles for vendor {vendor_id}...")
    response = requests.get(f"{API_BASE}/storage-guard/vendor-vehicles?vendor_id={vendor_id}")
    
    if response.ok:
        data = response.json()
        vehicles = data.get('vehicles', [])
        print(f"\n📊 Total vehicles for this vendor: {len(vehicles)}")
        
        if vehicles:
            print("\n🚛 Vehicle List:")
            for v in vehicles:
                status_icon = "✅" if v.get('status') == 'AVAILABLE' else "🚫"
                print(f"   {status_icon} {v.get('vehicle_number')} - {v.get('vehicle_type')}")
                print(f"      Driver: {v.get('driver_name')} ({v.get('driver_phone')})")
                print(f"      Status: {v.get('status')}")
        
        print("\n💡 Next Steps:")
        print("   1. Go to Vendor Dashboard → Vehicles tab")
        print("   2. You should see the vehicles listed")
        print("   3. Go to Pending bookings → Confirm a booking")
        print("   4. Select a vehicle from the dropdown")
        print("   5. Farmer will see vehicle details automatically!")

if __name__ == "__main__":
    try:
        add_test_vehicle()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
