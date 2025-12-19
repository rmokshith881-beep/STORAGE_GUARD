"""
Database Initialization Script
Creates sample users for testing all user types
"""
import sys
sys.path.append('.')

from app.connections.postgres_connection import get_db
from app.schemas.postgres_base import User, Farmer, Vendor, Buyer, Landowner, AgriCopilot, Admin
from app.core.security import get_password_hash
from uuid import uuid4
from datetime import datetime

def create_sample_users():
    """Create sample users for testing"""
    
    print("="*70)
    print("🚀 DATABASE INITIALIZATION - Creating Sample Users")
    print("="*70)
    
    db = next(get_db())
    
    try:
        # Default password for all test users
        password = "Test@1234"
        password_hash = get_password_hash(password)
        
        print(f"\n📝 Default password for all test users: {password}\n")
        
        # ==================== CREATE FARMER ====================
        print("👨‍🌾 Creating test farmer...")
        
        farmer_user = User(
            id=uuid4(),
            role="farmer",
            email="farmer.test@example.com",
            phone="+919876543210",
            full_name="Test Farmer",
            password_hash=password_hash,
            address_line1="Test Farm Address",
            city="Hyderabad",
            state="Telangana",
            postal_code="500001",
            is_active=True,
            is_verified=False,
            created_at=datetime.utcnow()
        )
        db.add(farmer_user)
        db.flush()
        
        farmer_user.set_custom_id(db)
        
        farmer_profile = Farmer(
            id=uuid4(),
            user_id=farmer_user.id,
            full_name="Test Farmer",
            email="farmer.test@example.com",
            phone="+919876543210",
            address_line1="Test Farm Address",
            city="Hyderabad",
            state="Telangana",
            postal_code="500001",
            farm_size=10.5,
            primary_crop_types="Rice, Wheat",
            years_of_experience=5,
            verification_status="pending",
            is_verified=False,
            created_at=datetime.utcnow()
        )
        db.add(farmer_profile)
        db.flush()
        
        print(f"✅ Farmer created:")
        print(f"   User ID: {farmer_user.id}")
        print(f"   Email: {farmer_user.email}")
        print(f"   Custom ID: {farmer_user.custom_id}")
        
        # ==================== CREATE VENDOR ====================
        print("\n🏪 Creating test vendor...")
        
        vendor_user = User(
            id=uuid4(),
            role="vendor",
            email="vendor.test@example.com",
            phone="+919876543211",
            full_name="Test Vendor",
            password_hash=password_hash,
            address_line1="Test Vendor Address",
            city="Hyderabad",
            state="Telangana",
            postal_code="500001",
            is_active=True,
            is_verified=False,
            created_at=datetime.utcnow()
        )
        db.add(vendor_user)
        db.flush()
        
        vendor_user.set_custom_id(db)
        
        vendor_profile = Vendor(
            id=uuid4(),
            user_id=vendor_user.id,
            full_name="Test Vendor",
            email="vendor.test@example.com",
            phone="+919876543211",
            address_line1="Test Vendor Address",
            city="Hyderabad",
            state="Telangana",
            postal_code="500001",
            business_name="Test Storage Solutions",
            business_type="storage",
            verification_status="pending",
            is_verified=False,
            created_at=datetime.utcnow()
        )
        db.add(vendor_profile)
        db.flush()
        
        print(f"✅ Vendor created:")
        print(f"   User ID: {vendor_user.id}")
        print(f"   Email: {vendor_user.email}")
        print(f"   Custom ID: {vendor_user.custom_id}")
        
        # ==================== CREATE BUYER ====================
        print("\n🛒 Creating test buyer...")
        
        buyer_user = User(
            id=uuid4(),
            role="buyer",
            email="buyer.test@example.com",
            phone="+919876543212",
            full_name="Test Buyer",
            password_hash=password_hash,
            address_line1="Test Buyer Address",
            city="Hyderabad",
            state="Telangana",
            postal_code="500001",
            is_active=True,
            is_verified=False,
            created_at=datetime.utcnow()
        )
        db.add(buyer_user)
        db.flush()
        
        buyer_user.set_custom_id(db)
        
        buyer_profile = Buyer(
            id=uuid4(),
            user_id=buyer_user.id,
            full_name="Test Buyer",
            email="buyer.test@example.com",
            phone="+919876543212",
            address_line1="Test Buyer Address",
            city="Hyderabad",
            state="Telangana",
            postal_code="500001",
            organization_name="Test Procurement Corp",
            buyer_type="wholesaler",
            verification_status="pending",
            is_verified=False,
            created_at=datetime.utcnow()
        )
        db.add(buyer_profile)
        db.flush()
        
        print(f"✅ Buyer created:")
        print(f"   User ID: {buyer_user.id}")
        print(f"   Email: {buyer_user.email}")
        print(f"   Custom ID: {buyer_user.custom_id}")
        
        # ==================== CREATE LANDOWNER ====================
        print("\n🏞️  Creating test landowner...")
        
        landowner_user = User(
            id=uuid4(),
            role="landowner",
            email="landowner.test@example.com",
            phone="+919876543213",
            full_name="Test Landowner",
            password_hash=password_hash,
            address_line1="Test Land Address",
            city="Hyderabad",
            state="Telangana",
            postal_code="500001",
            is_active=True,
            is_verified=False,
            created_at=datetime.utcnow()
        )
        db.add(landowner_user)
        db.flush()
        
        landowner_user.set_custom_id(db)
        
        landowner_profile = Landowner(
            id=uuid4(),
            user_id=landowner_user.id,
            full_name="Test Landowner",
            email="landowner.test@example.com",
            phone="+919876543213",
            address_line1="Test Land Address",
            city="Hyderabad",
            state="Telangana",
            postal_code="500001",
            total_land_area=25.0,
            current_land_use="cultivated",
            verification_status="pending",
            is_verified=False,
            created_at=datetime.utcnow()
        )
        db.add(landowner_profile)
        db.flush()
        
        print(f"✅ Landowner created:")
        print(f"   User ID: {landowner_user.id}")
        print(f"   Email: {landowner_user.email}")
        print(f"   Custom ID: {landowner_user.custom_id}")
        
        # ==================== CREATE AGRI-COPILOT ====================
        print("\n🚁 Creating test agri-copilot...")
        
        copilot_user = User(
            id=uuid4(),
            role="agri_copilot",
            email="copilot.test@example.com",
            phone="+919876543214",
            full_name="Test Agri Copilot",
            password_hash=password_hash,
            address_line1="Test Copilot Address",
            city="Hyderabad",
            state="Telangana",
            postal_code="500001",
            is_active=True,
            is_verified=False,
            created_at=datetime.utcnow()
        )
        db.add(copilot_user)
        db.flush()
        
        copilot_user.set_custom_id(db)
        
        copilot_profile = AgriCopilot(
            id=uuid4(),
            user_id=copilot_user.id,
            full_name="Test Agri Copilot",
            email="copilot.test@example.com",
            phone="+919876543214",
            address_line1="Test Copilot Address",
            city="Hyderabad",
            state="Telangana",
            postal_code="500001",
            aadhar_number="123456789012",
            password_hash=password_hash,
            verification_status="pending",
            is_verified=False,
            created_at=datetime.utcnow()
        )
        db.add(copilot_profile)
        copilot_profile.set_custom_id(db)
        db.flush()
        
        print(f"✅ Agri-Copilot created:")
        print(f"   User ID: {copilot_user.id}")
        print(f"   Email: {copilot_user.email}")
        print(f"   Custom ID: {copilot_profile.custom_id}")
        
        # Commit all changes
        db.commit()
        
        print("\n" + "="*70)
        print("✅ DATABASE INITIALIZATION COMPLETE!")
        print("="*70)
        print("\n📋 SUMMARY:")
        print(f"   Total users created: 5")
        print(f"   Password for all: {password}")
        print("\n📝 USER IDs FOR TESTING:")
        print(f"   Farmer:     {farmer_user.id}")
        print(f"   Vendor:     {vendor_user.id}")
        print(f"   Buyer:      {buyer_user.id}")
        print(f"   Landowner:  {landowner_user.id}")
        print(f"   Copilot:    {copilot_user.id}")
        
        print("\n🧪 TEST UNIFIED ENDPOINTS:")
        print(f"   POST /admin/users/farmer/{farmer_user.id}/approve")
        print(f"   POST /admin/users/vendor/{vendor_user.id}/approve")
        print(f"   POST /admin/users/buyer/{buyer_user.id}/reject")
        print(f"   POST /admin/users/landowner/{landowner_user.id}/verify")
        print(f"   POST /admin/users/agri-copilot/{copilot_user.id}/approve")
        
        return {
            'farmer_id': str(farmer_user.id),
            'vendor_id': str(vendor_user.id),
            'buyer_id': str(buyer_user.id),
            'landowner_id': str(landowner_user.id),
            'copilot_id': str(copilot_user.id)
        }
        
    except Exception as e:
        db.rollback()
        print(f"\n💥 ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return None
    finally:
        db.close()


if __name__ == "__main__":
    create_sample_users()
