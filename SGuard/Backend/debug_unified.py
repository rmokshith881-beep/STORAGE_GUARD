"""
Debug script to test unified endpoint directly and see detailed error
"""
import sys
sys.path.append('.')

from app.connections.postgres_connection import get_db
from app.schemas.postgres_base import User, Farmer, Admin
from app.routers.admin_routes import _approve_user_unified
from uuid import UUID
import asyncio

async def test_direct():
    """Test the function directly to see error"""
    
    print("="*70)
    print("🔍 DIRECT FUNCTION TEST")
    print("="*70)
    
    db = next(get_db())
    
    try:
        # Get a farmer
        farmer = db.query(Farmer).first()
        if not farmer:
            print("❌ No farmers found")
            return
        
        print(f"\n✅ Found farmer: {farmer.full_name} (ID: {farmer.id})")
        
        # Get admin
        admin_user = db.query(User).filter(User.role == "admin").first()
        if not admin_user:
            print("❌ No admin found")
            return
        
        print(f"✅ Found admin: {admin_user.email}")
        
        # Test the function
        print(f"\n🧪 Testing _approve_user_unified()...")
        result = await _approve_user_unified(
            user_type="farmer",
            user_id=farmer.id,
            db=db,
            current_admin=admin_user
        )
        
        print(f"\n✅ SUCCESS!")
        print(f"Result: {result}")
        
    except Exception as e:
        print(f"\n💥 ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    asyncio.run(test_direct())
