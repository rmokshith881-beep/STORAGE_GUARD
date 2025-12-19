"""
Test vendor bookings integration
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import text
from app.connections.postgres_connection import get_db

def test_vendor_bookings():
    """Test if vendor_id is populated in bookings"""
    db = next(get_db())
    
    try:
        print("🔍 Checking Storage Bookings and Vendors integration...\n")
        
        # 1. Get all bookings with vendor info
        result = db.execute(text("""
            SELECT 
                sb.id as booking_id,
                sb.farmer_id,
                sb.location_id,
                sb.vendor_id,
                sb.crop_type,
                sb.booking_status,
                sl.vendor_id as location_vendor_id,
                v.id as vendor_id_check,
                v.business_name
            FROM storage_bookings sb
            LEFT JOIN storage_locations sl ON sb.location_id = sl.id
            LEFT JOIN vendors v ON sb.vendor_id = v.id
            LIMIT 10;
        """)).fetchall()
        
        print("📋 Sample Bookings with Vendor Info:")
        print("-" * 100)
        for row in result:
            booking_id, farmer_id, location_id, vendor_id, crop_type, status, loc_vendor, vendor_check, vendor_name = row
            print(f"Booking: {str(booking_id)[:8]}...")
            print(f"  Farmer: {str(farmer_id)[:8]}...")
            print(f"  Location: {str(location_id)[:8]}... → Vendor: {str(loc_vendor)[:8] if loc_vendor else 'NULL'}...")
            print(f"  Booking Vendor ID: {str(vendor_id)[:8] if vendor_id else 'NULL'}...")
            print(f"  Vendor Name: {vendor_name or 'N/A'}")
            print(f"  Status: {status}")
            print()
        
        # 2. Get vendor count
        vendor_count = db.execute(text("SELECT COUNT(*) FROM vendors;")).scalar()
        print(f"\n📊 Total Vendors in DB: {vendor_count}")
        
        # 3. Get bookings count
        booking_count = db.execute(text("SELECT COUNT(*) FROM storage_bookings;")).scalar()
        print(f"📊 Total Bookings in DB: {booking_count}")
        
        # 4. Get bookings with NULL vendor_id
        null_vendor_count = db.execute(text("""
            SELECT COUNT(*) FROM storage_bookings WHERE vendor_id IS NULL;
        """)).scalar()
        print(f"⚠️  Bookings with NULL vendor_id: {null_vendor_count}")
        
        # 5. Get bookings with valid vendor_id
        valid_vendor_count = db.execute(text("""
            SELECT COUNT(*) FROM storage_bookings WHERE vendor_id IS NOT NULL;
        """)).scalar()
        print(f"✅ Bookings with valid vendor_id: {valid_vendor_count}")
        
        # 6. List all vendors
        print("\n📍 All Vendors in System:")
        print("-" * 100)
        vendors = db.execute(text("""
            SELECT id, user_id, business_name, email, city
            FROM vendors
            LIMIT 20;
        """)).fetchall()
        
        for vendor_id, user_id, business_name, email, city in vendors:
            # Count bookings for this vendor
            booking_count = db.execute(text("""
                SELECT COUNT(*) FROM storage_bookings WHERE vendor_id = :vid;
            """), {"vid": vendor_id}).scalar()
            
            print(f"Vendor: {business_name}")
            print(f"  ID: {vendor_id}")
            print(f"  User: {user_id}")
            print(f"  Email: {email}")
            print(f"  City: {city}")
            print(f"  Bookings: {booking_count}")
            print()
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    test_vendor_bookings()
