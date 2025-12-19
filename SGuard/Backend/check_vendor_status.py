"""
Check vendor functionality and database status
"""
import sys
sys.path.append('.')

from app.connections.postgres_connection import get_db
from app.schemas.postgres_base import User, Vendor
from uuid import UUID

def check_vendor_status():
    """Check the vendor in the database"""
    
    vendor_id = "47ac92a5-5be0-4089-956b-18b6509cec58"
    
    print("="*70)
    print("🔍 CHECKING VENDOR STATUS")
    print("="*70)
    
    db = next(get_db())
    
    try:
        # Check if vendor exists in vendors table
        print(f"\n📋 Searching for vendor ID: {vendor_id}")
        
        vendor = db.query(Vendor).filter(Vendor.id == UUID(vendor_id)).first()
        
        if not vendor:
            print("❌ Vendor NOT found in vendors table")
            
            # Check if it's a user_id instead
            print("\n🔄 Checking if this is a user_id...")
            vendor_by_user = db.query(Vendor).filter(Vendor.user_id == UUID(vendor_id)).first()
            
            if vendor_by_user:
                print(f"✅ Found vendor by user_id!")
                vendor = vendor_by_user
            else:
                print("❌ Vendor not found by user_id either")
                return
        
        print(f"\n✅ VENDOR FOUND!")
        print(f"{'='*70}")
        print(f"Vendor ID: {vendor.id}")
        print(f"User ID: {vendor.user_id}")
        print(f"Full Name: {vendor.full_name}")
        print(f"Email: {vendor.email}")
        print(f"Phone: {vendor.phone}")
        print(f"Business Name: {vendor.business_name}")
        print(f"Business Type: {vendor.business_type}")
        print(f"Verification Status: {vendor.verification_status}")
        print(f"Is Verified: {vendor.is_verified}")
        print(f"Rating: {vendor.rating_avg} ({vendor.rating_count} reviews)")
        print(f"{'='*70}")
        
        # Check the User record
        print(f"\n👤 Checking User Record...")
        user = db.query(User).filter(User.id == vendor.user_id).first()
        
        if user:
            print(f"✅ User found!")
            print(f"User Email: {user.email}")
            print(f"User Role: {user.role}")
            print(f"User Is Active: {user.is_active}")
            print(f"User Is Verified: {user.is_verified}")
            print(f"User Verification Status: {getattr(user, 'verification_status', 'N/A')}")
        else:
            print(f"❌ User record NOT found for user_id: {vendor.user_id}")
        
        # Check for storage locations
        print(f"\n🏪 Checking Storage Locations...")
        from app.schemas.postgres_base import StorageLocation
        locations = db.query(StorageLocation).filter(
            StorageLocation.vendor_id == vendor.user_id
        ).all()
        
        if locations:
            print(f"✅ Found {len(locations)} storage location(s)")
            for loc in locations:
                print(f"   - {loc.name} ({loc.city}, {loc.state})")
                print(f"     Capacity: {loc.total_capacity_kg} kg")
                print(f"     Type: {loc.storage_type}")
                print(f"     Available: {loc.available_capacity_kg} kg")
        else:
            print(f"⚠️  No storage locations found for this vendor")
        
        # Check for bookings
        print(f"\n📦 Checking Storage Bookings...")
        from app.schemas.postgres_base import StorageBooking
        bookings = db.query(StorageBooking).filter(
            StorageBooking.vendor_id == vendor.user_id
        ).all()
        
        if bookings:
            print(f"✅ Found {len(bookings)} booking(s)")
            for booking in bookings[:5]:  # Show first 5
                print(f"   - Booking ID: {booking.id}")
                print(f"     Status: {booking.status}")
                print(f"     Farmer: {booking.farmer_id}")
                print(f"     Crop: {booking.crop_name} ({booking.quantity_kg} kg)")
                print(f"     Vendor Confirmed: {booking.vendor_confirmed}")
        else:
            print(f"⚠️  No bookings found for this vendor")
        
        print(f"\n{'='*70}")
        print("🎯 VENDOR STATUS SUMMARY")
        print(f"{'='*70}")
        
        issues = []
        
        if not vendor.is_verified:
            issues.append("❌ Vendor is NOT verified")
        else:
            print("✅ Vendor is verified")
        
        if not user or not user.is_active:
            issues.append("❌ User account is NOT active")
        else:
            print("✅ User account is active")
        
        if not user or not user.is_verified:
            issues.append("❌ User account is NOT verified")
        else:
            print("✅ User account is verified")
        
        if not locations:
            issues.append("⚠️  No storage locations (vendor cannot receive bookings)")
        else:
            print(f"✅ Has {len(locations)} storage location(s)")
        
        if issues:
            print(f"\n⚠️  ISSUES FOUND:")
            for issue in issues:
                print(f"   {issue}")
            
            print(f"\n💡 TO FIX:")
            if not vendor.is_verified:
                print(f"   1. Approve vendor:")
                print(f"      POST /admin/users/vendor/{vendor.id}/approve")
            if not locations:
                print(f"   2. Create storage location via vendor dashboard")
        else:
            print(f"\n✅ ALL CHECKS PASSED - Vendor should be working!")
        
    except Exception as e:
        print(f"\n💥 ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    check_vendor_status()
