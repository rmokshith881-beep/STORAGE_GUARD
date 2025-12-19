"""
Create Vendor Profile and Add Vehicles
"""

import sys
sys.path.insert(0, '.')

from app.connections.postgres_connection import get_db
from app.schemas import postgres_base as models
from uuid import UUID

USER_ID = "2efc5f08-2b0a-4c9a-822e-14838d3cf5f8"

def create_vendor_and_vehicles():
    db = next(get_db())
    
    print(f"\n📋 Checking user: {USER_ID}")
    
    # Check if user exists
    user = db.query(models.User).filter(models.User.id == UUID(USER_ID)).first()
    if not user:
        print(f"❌ User not found!")
        return
    
    print(f"✅ User found: {user.full_name}")
    print(f"   Role: {user.role}")
    
    # Check if vendor profile exists
    vendor = db.query(models.Vendor).filter(models.Vendor.user_id == UUID(USER_ID)).first()
    
    if not vendor:
        print(f"\n📝 Creating vendor profile...")
        vendor = models.Vendor(
            user_id=UUID(USER_ID),
            business_name=f"{user.full_name}'s Storage Services",
            phone=user.phone if hasattr(user, 'phone') else "9999999999",
            storage_types="cold_storage,warehouse,grain_silo"
        )
        db.add(vendor)
        db.commit()
        db.refresh(vendor)
        print(f"✅ Vendor created: {vendor.business_name}")
    else:
        print(f"\n✅ Vendor already exists: {vendor.business_name}")
    
    vendor_id = str(vendor.id)
    print(f"   Vendor ID: {vendor_id}")
    
    # Add vehicles
    print(f"\n🚛 Adding vehicles...")
    
    vehicles_data = [
        {
            "vehicle_type": "Truck",
            "vehicle_number": "AP-09-XY-7890",
            "driver_name": "Ramesh Kumar",
            "driver_phone": "9988776655",
            "capacity_kg": 5000.0
        },
        {
            "vehicle_type": "Mini Truck",
            "vehicle_number": "AP-10-AB-3456",
            "driver_name": "Vijay Reddy",
            "driver_phone": "9988776656",
            "capacity_kg": 3000.0
        },
        {
            "vehicle_type": "Tempo",
            "vehicle_number": "AP-11-CD-6789",
            "driver_name": "Sunil Babu",
            "driver_phone": "9988776657",
            "capacity_kg": 2500.0
        }
    ]
    
    for vehicle_data in vehicles_data:
        # Check if vehicle already exists
        existing = db.query(models.TransportVehicle).filter(
            models.TransportVehicle.vehicle_number == vehicle_data['vehicle_number']
        ).first()
        
        if existing:
            print(f"⚠️ {vehicle_data['vehicle_number']} already exists")
            continue
        
        vehicle = models.TransportVehicle(
            vendor_id=vendor.id,
            vehicle_type=vehicle_data['vehicle_type'],
            vehicle_number=vehicle_data['vehicle_number'],
            driver_name=vehicle_data['driver_name'],
            driver_phone=vehicle_data['driver_phone'],
            capacity_kg=vehicle_data['capacity_kg'],
            status='available'
        )
        db.add(vehicle)
        print(f"✅ Added: {vehicle_data['vehicle_number']} - {vehicle_data['vehicle_type']}")
    
    db.commit()
    
    # Verify
    print(f"\n🔍 Final Verification:")
    all_vehicles = db.query(models.TransportVehicle).filter(
        models.TransportVehicle.vendor_id == vendor.id
    ).all()
    
    print(f"✅ Total vehicles for this vendor: {len(all_vehicles)}")
    for v in all_vehicles:
        print(f"   • {v.vehicle_number} - {v.vehicle_type} (Driver: {v.driver_name})")
    
    print(f"\n💡 Next Steps:")
    print(f"   1. Login with user_id: {USER_ID}")
    print(f"   2. Go to Vendor Dashboard → Vehicles tab")
    print(f"   3. You should see {len(all_vehicles)} vehicles")
    print(f"   4. Confirm a booking and assign a vehicle!")

if __name__ == "__main__":
    create_vendor_and_vehicles()
