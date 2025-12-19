"""
Check transport assignment for the last vendor-approved booking
"""
import sys
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from app.connections.postgres_connection import engine, get_db
from app.schemas import postgres_base as models

def check_transport():
    """Check the most recent vendor-confirmed booking for transport assignment"""
    with Session(engine) as db:
        # Get the most recent vendor-confirmed booking
        booking = db.query(models.StorageBooking).filter(
            models.StorageBooking.vendor_confirmed == True
        ).order_by(
            models.StorageBooking.updated_at.desc()
        ).first()
        
        if not booking:
            print("❌ No vendor-confirmed bookings found")
            return
        
        print("\n" + "="*70)
        print("📋 LAST VENDOR-APPROVED BOOKING")
        print("="*70)
        print(f"Booking ID: {booking.id}")
        print(f"Crop Type: {booking.crop_type}")
        print(f"Quantity: {booking.quantity_kg} kg")
        print(f"Farmer ID: {booking.farmer_id}")
        print(f"Vendor ID: {booking.vendor_id}")
        print(f"Booking Status: {booking.booking_status}")
        print(f"Vendor Confirmed: {booking.vendor_confirmed}")
        print(f"Confirmed At: {booking.vendor_confirmed_at}")
        print(f"Created At: {booking.created_at}")
        print(f"Updated At: {booking.updated_at}")
        
        # Check for transport bookings
        print("\n" + "-"*70)
        print("🚗 TRANSPORT ASSIGNMENT")
        print("-"*70)
        
        transports = db.query(models.TransportBooking).filter(
            models.TransportBooking.farmer_id == booking.farmer_id
        ).order_by(
            models.TransportBooking.created_at.desc()
        ).all()
        
        if not transports:
            print("❌ NO TRANSPORT ASSIGNED")
            print("   No TransportBooking records found for this farmer")
        else:
            print(f"✅ Found {len(transports)} transport booking(s):\n")
            for idx, transport in enumerate(transports, 1):
                print(f"  [{idx}] Transport ID: {transport.id}")
                print(f"      Status: {transport.booking_status}")
                print(f"      Payment Status: {transport.payment_status}")
                print(f"      Pickup Location: {transport.pickup_location}")
                print(f"      Delivery Location: {transport.delivery_location}")
                print(f"      Crop: {transport.crop_type}")
                print(f"      Quantity: {transport.quantity_kg} kg")
                print(f"      Pickup Date: {transport.pickup_date}")
                print(f"      Created At: {transport.created_at}")
                print()
        
        # Also check if booking has transport_booking_id set (if column exists)
        print("-"*70)
        if hasattr(booking, 'transport_booking_id') and booking.transport_booking_id:
            print(f"✅ Booking has transport_booking_id: {booking.transport_booking_id}")
            linked_transport = db.query(models.TransportBooking).filter(
                models.TransportBooking.id == booking.transport_booking_id
            ).first()
            if linked_transport:
                print(f"   ✅ Transport found and linked!")
            else:
                print(f"   ⚠️ transport_booking_id set but record not found")
        else:
            print("ℹ️ Booking doesn't have transport_booking_id field/value")
        
        print("\n" + "="*70)

if __name__ == "__main__":
    try:
        check_transport()
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
