import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.connections.postgres_connection import get_db
from app.schemas.postgres_base import Vendor, User

def check_vendors():
    db = next(get_db())
    try:
        vendors = db.query(Vendor).all()
        print(f"\n{'='*80}")
        print(f"Total vendors in database: {len(vendors)}")
        print(f"{'='*80}\n")
        
        if vendors:
            for v in vendors:
                user = db.query(User).filter(User.id == v.user_id).first()
                print(f"Vendor ID: {v.id}")
                print(f"  User ID: {v.user_id}")
                print(f"  Business Name: {v.business_name}")
                print(f"  Email: {v.email}")
                print(f"  Full Name: {v.full_name}")
                print("-" * 80)
        else:
            print("❌ No vendors found in database!")
            print("\n📝 To create a vendor:")
            print("   1. Use Admin Panel: /admin/register/vendor")
            print("   2. Or use the vendor registration endpoint")
        
        # Check the vendor_id from the error
        error_vendor_id = "33a2c3b4-68d6-4021-9b5b-1fb750bff384"
        print(f"\n🔍 Checking specific vendor from error log...")
        print(f"   Looking for vendor_id: {error_vendor_id}")
        
        vendor_exists = db.query(Vendor).filter(Vendor.id == error_vendor_id).first()
        if vendor_exists:
            print(f"   ✅ Vendor exists!")
        else:
            print(f"   ❌ Vendor NOT FOUND in database!")
            print(f"   This is why the bid submission failed - foreign key constraint violation")
            
            # Check if this might be a user_id instead
            user_check = db.query(User).filter(User.id == error_vendor_id).first()
            if user_check:
                print(f"\n   ⚠️ FOUND: This ID exists in Users table!")
                print(f"      Email: {user_check.email}")
                print(f"      Name: {user_check.name}")
                print(f"      Role: {user_check.role}")
                print(f"\n   🔧 ISSUE: The frontend is sending user_id instead of vendor_id!")
                print(f"      The Vendor table should have a record with user_id={error_vendor_id}")
                
                # Check if vendor record exists for this user
                vendor_for_user = db.query(Vendor).filter(Vendor.user_id == error_vendor_id).first()
                if vendor_for_user:
                    print(f"\n   ✅ Found vendor record for this user:")
                    print(f"      Vendor ID: {vendor_for_user.id}")
                    print(f"      Business Name: {vendor_for_user.business_name}")
                else:
                    print(f"\n   ❌ No vendor record found for this user_id!")
                    print(f"      User is in database but doesn't have a vendor profile")
    finally:
        db.close()

if __name__ == "__main__":
    check_vendors()
