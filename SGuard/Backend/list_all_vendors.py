"""
List all vendors and users in the database
"""
import sys
sys.path.append('.')

from app.connections.postgres_connection import get_db
from app.schemas.postgres_base import User, Vendor

def list_all_vendors():
    """List all vendors in the database"""
    
    print("="*70)
    print("📋 LISTING ALL VENDORS")
    print("="*70)
    
    db = next(get_db())
    
    try:
        # Get all vendors
        vendors = db.query(Vendor).all()
        
        print(f"\n✅ Found {len(vendors)} vendor(s) in the database\n")
        
        if not vendors:
            print("⚠️  No vendors found. Database might be empty.")
            print("\n💡 To create a vendor, use:")
            print("   POST /admin/register/vendor")
            return
        
        for i, vendor in enumerate(vendors, 1):
            print(f"{'='*70}")
            print(f"VENDOR #{i}")
            print(f"{'='*70}")
            print(f"Vendor ID: {vendor.id}")
            print(f"User ID: {vendor.user_id}")
            print(f"Full Name: {vendor.full_name}")
            print(f"Email: {vendor.email}")
            print(f"Phone: {vendor.phone}")
            print(f"Business Name: {vendor.business_name or 'N/A'}")
            print(f"Business Type: {vendor.business_type or 'N/A'}")
            print(f"Verification Status: {vendor.verification_status}")
            print(f"Is Verified: {vendor.is_verified}")
            print(f"Created: {vendor.created_at}")
            print()
        
        # Also check users with vendor role
        print(f"\n{'='*70}")
        print("👤 USERS WITH VENDOR ROLE")
        print(f"{'='*70}\n")
        
        vendor_users = db.query(User).filter(User.role == "vendor").all()
        
        print(f"✅ Found {len(vendor_users)} user(s) with vendor role\n")
        
        for i, user in enumerate(vendor_users, 1):
            print(f"USER #{i}")
            print(f"  ID: {user.id}")
            print(f"  Email: {user.email}")
            print(f"  Name: {user.full_name}")
            print(f"  Active: {user.is_active}")
            print(f"  Verified: {user.is_verified}")
            print()
        
        # Check if user 47ac92a5-5be0-4089-956b-18b6509cec58 exists
        from uuid import UUID
        test_id = "47ac92a5-5be0-4089-956b-18b6509cec58"
        
        print(f"\n{'='*70}")
        print(f"🔍 CHECKING ID: {test_id}")
        print(f"{'='*70}\n")
        
        user = db.query(User).filter(User.id == UUID(test_id)).first()
        if user:
            print(f"✅ Found as USER:")
            print(f"   Email: {user.email}")
            print(f"   Name: {user.full_name}")
            print(f"   Role: {user.role}")
            print(f"   Active: {user.is_active}")
            print(f"   Verified: {user.is_verified}")
            
            # Check if has vendor profile
            vendor_profile = db.query(Vendor).filter(Vendor.user_id == UUID(test_id)).first()
            if vendor_profile:
                print(f"\n✅ Has Vendor Profile:")
                print(f"   Vendor ID: {vendor_profile.id}")
                print(f"   Business Name: {vendor_profile.business_name}")
                print(f"   Verification Status: {vendor_profile.verification_status}")
            else:
                print(f"\n❌ No Vendor Profile found")
                print(f"   This user has role 'vendor' but no vendor profile!")
                print(f"\n💡 TO FIX: Create vendor profile for this user")
        else:
            print(f"❌ ID not found as USER either")
            print(f"\n💡 This ID does not exist in the database.")
            print(f"   You may need to:")
            print(f"   1. Create a new vendor: POST /admin/register/vendor")
            print(f"   2. Or use a different vendor ID from the list above")
        
    except Exception as e:
        print(f"\n💥 ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    list_all_vendors()
