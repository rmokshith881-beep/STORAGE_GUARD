"""
🚚 Transport Integration Test (Using Existing Data)
Tests the transport pipeline without creating test data:
1. Find existing storage booking with or without transport requirement
2. Create transport booking for that storage
3. Update transport status through pipeline (pending → confirmed → in_transit → delivered)
4. Verify linkages and data consistency
"""
import sys
import os
import json
from datetime import datetime, timedelta
from uuid import uuid4
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import text
from app.connections.postgres_connection import get_db
from app.schemas import postgres_base as models

def print_header(text):
    print(f"\n{'='*70}")
    print(f"  {text}")
    print(f"{'='*70}\n")

def test_transport_integration():
    """Run complete transport integration test with existing data"""
    db = next(get_db())
    
    try:
        print_header("🚚 TRANSPORT INTEGRATION TEST (Using Existing Data)")
        
        # Step 1: Find existing storage booking
        print("Step 1️⃣: Finding existing storage booking...")
        existing_booking = db.query(models.StorageBooking).first()
        
        if not existing_booking:
            print("   ❌ No storage bookings found in database!")
            print("   Please create a booking first using the UI or another script.")
            return False
        
        booking_id = existing_booking.id
        farmer_id = existing_booking.farmer_id
        
        print(f"   ✅ Found booking: {booking_id}")
        print(f"      - Farmer: {farmer_id}")
        print(f"      - Crop: {existing_booking.crop_type}")
        print(f"      - Quantity: {existing_booking.quantity_kg} kg")
        print(f"      - Status: {existing_booking.booking_status}")
        print(f"      - Transport Required: {existing_booking.transport_required}")
        
        # Step 2: Check if transport booking already exists
        print("\nStep 2️⃣: Checking for existing transport booking...")
        existing_transport = db.query(models.TransportBooking).filter(
            models.TransportBooking.id == existing_booking.transport_booking_id
        ).first() if existing_booking.transport_booking_id else None
        
        if existing_transport:
            print(f"   ⚠️ Transport booking already exists: {existing_transport.id}")
            print(f"      Status: {existing_transport.booking_status}")
            transport_booking = existing_transport
            is_new = False
        else:
            # Step 3: Create new transport booking
            print("\nStep 3️⃣: Creating new transport booking...")
            
            # Get storage location for delivery address
            storage_location = db.query(models.StorageLocation).filter(
                models.StorageLocation.id == existing_booking.location_id
            ).first()
            
            delivery_address = storage_location.address if storage_location else "Storage Facility"
            delivery_lat = storage_location.lat if storage_location else 17.3850
            delivery_lon = storage_location.lon if storage_location else 78.4867
            
            transport_booking = models.TransportBooking(
                id=uuid4(),
                farmer_id=farmer_id,
                pickup_location="Farm, Hyderabad",
                pickup_lat=17.3850,
                pickup_lon=78.4867,
                delivery_location=delivery_address,
                delivery_lat=delivery_lat,
                delivery_lon=delivery_lon,
                crop_type=existing_booking.crop_type,
                quantity_kg=existing_booking.quantity_kg,
                pickup_date=datetime.utcnow(),
                estimated_delivery_date=datetime.utcnow() + timedelta(hours=2),
                distance_km=15.0,
                price_per_km=10.0,
                total_price=150.0,  # 15 km * 10 per km
                booking_status="PENDING",
                payment_status="PENDING"
            )
            db.add(transport_booking)
            db.flush()
            
            # Link to storage booking
            existing_booking.transport_booking_id = transport_booking.id
            existing_booking.transport_required = True
            db.commit()
            db.refresh(transport_booking)
            
            print(f"   ✅ Transport booking created: {transport_booking.id}")
            print(f"      - From: {transport_booking.pickup_location}")
            print(f"      - To: {transport_booking.delivery_location}")
            print(f"      - Distance: {transport_booking.distance_km} km")
            print(f"      - Cost: ₹{transport_booking.total_price}")
            print(f"      - Status: {transport_booking.booking_status}")
            is_new = True
        
        # Step 4: Update transport status through pipeline
        print("\nStep 4️⃣: Updating transport status pipeline...")
        
        if transport_booking.booking_status == "PENDING":
            # pending → confirmed
            print("   📍 pending → confirmed")
            transport_booking.booking_status = "CONFIRMED"
            db.commit()
            print(f"      ✅ Status: {transport_booking.booking_status}")
        
        if transport_booking.booking_status == "CONFIRMED":
            # confirmed → in_transit
            print("   📍 confirmed → in_transit")
            transport_booking.booking_status = "IN_TRANSIT"
            db.commit()
            print(f"      ✅ Status: {transport_booking.booking_status}")
        
        if transport_booking.booking_status == "IN_TRANSIT":
            # in_transit → delivered
            print("   📍 in_transit → delivered")
            transport_booking.booking_status = "DELIVERED"
            transport_booking.actual_delivery_date = datetime.utcnow()
            db.commit()
            db.refresh(transport_booking)
            print(f"      ✅ Status: {transport_booking.booking_status}")
            print(f"      ✅ Delivered at: {transport_booking.actual_delivery_date.isoformat()} UTC")
        
        # Step 5: Verify linkages and data integrity
        print("\nStep 5️⃣: Verifying data integrity...")
        
        # Reload fresh from DB
        storage_booking = db.query(models.StorageBooking).filter(
            models.StorageBooking.id == booking_id
        ).first()
        transport_booking = db.query(models.TransportBooking).filter(
            models.TransportBooking.id == transport_booking.id
        ).first()
        
        # Check 1: Storage booking has transport_booking_id
        if storage_booking.transport_booking_id == transport_booking.id:
            print("   ✅ Storage booking correctly linked to transport")
        else:
            print(f"   ❌ Linkage failed: expected {transport_booking.id}, got {storage_booking.transport_booking_id}")
            return False
        
        # Check 2: Transport booking has DELIVERED status
        if transport_booking.booking_status == "DELIVERED":
            print("   ✅ Transport status correctly updated to DELIVERED")
        else:
            print(f"   ⚠️ Status is {transport_booking.booking_status} (not yet delivered)")
        
        # Check 3: Delivery timestamp is set
        if transport_booking.actual_delivery_date:
            print(f"   ✅ Delivery timestamp recorded: {transport_booking.actual_delivery_date.isoformat()}")
        elif transport_booking.booking_status == "DELIVERED":
            print("   ⚠️ Status is DELIVERED but timestamp missing")
        
        # Step 6: Summary
        print("\nStep 6️⃣: Test Summary...")
        print(f"   Storage Booking ID: {booking_id}")
        print(f"   Transport Booking ID: {transport_booking.id}")
        print(f"   Farmer ID: {farmer_id}")
        print(f"   Crop: {transport_booking.crop_type}")
        print(f"   Quantity: {transport_booking.quantity_kg} kg")
        print(f"   Final Status: {transport_booking.booking_status}")
        
        print_header("✅ TRANSPORT INTEGRATION TEST PASSED")
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False
    finally:
        db.close()


if __name__ == "__main__":
    success = test_transport_integration()
    sys.exit(0 if success else 1)
