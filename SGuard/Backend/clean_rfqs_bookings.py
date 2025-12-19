"""
🧹 Clean RFQs and Bookings Data
Remove all RFQs, Bids, and Bookings to start fresh
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import Session
from app.connections.postgres_connection import SessionLocal
from app.schemas.postgres_base import StorageRFQ, StorageBid, StorageBooking, CropInspection
from sqlalchemy import func

def clean_rfqs_and_bookings():
    """Remove all RFQs, Bids, and Bookings"""
    db = SessionLocal()
    
    try:
        print("\n" + "="*60)
        print("🧹 CLEANING RFQs AND BOOKINGS DATA")
        print("="*60 + "\n")
        
        # Count before deletion
        rfq_count = db.query(StorageRFQ).count()
        bid_count = db.query(StorageBid).count()
        booking_count = db.query(StorageBooking).count()
        inspection_count = db.query(CropInspection).count()
        
        print(f"📊 Current Data:")
        print(f"   RFQs: {rfq_count}")
        print(f"   Bids: {bid_count}")
        print(f"   Bookings: {booking_count}")
        print(f"   Quality Inspections: {inspection_count}")
        print()
        
        # Confirm deletion
        print("⚠️  This will DELETE:")
        print("   ✓ All RFQs")
        print("   ✓ All Bids")
        print("   ✓ All Bookings")
        print("   ✓ Quality Inspections (optional)")
        print()
        
        confirm = input("Type 'YES' to proceed: ").strip()
        
        if confirm != 'YES':
            print("❌ Cancelled. No data was deleted.")
            return
        
        # Ask about quality inspections
        keep_inspections = input("\nKeep Quality Inspections? (y/n): ").strip().lower()
        
        print("\n🗑️  Deleting data...")
        
        # Delete in correct order (foreign key constraints)
        
        # 1. Delete Bids first (references RFQs)
        deleted_bids = db.query(StorageBid).delete()
        print(f"   ✅ Deleted {deleted_bids} Bids")
        
        # 2. Delete RFQs
        deleted_rfqs = db.query(StorageRFQ).delete()
        print(f"   ✅ Deleted {deleted_rfqs} RFQs")
        
        # 3. Delete Bookings
        deleted_bookings = db.query(StorageBooking).delete()
        print(f"   ✅ Deleted {deleted_bookings} Bookings")
        
        # 4. Optionally delete Quality Inspections
        if keep_inspections != 'y':
            deleted_inspections = db.query(CropInspection).delete()
            print(f"   ✅ Deleted {deleted_inspections} Quality Inspections")
        else:
            print(f"   ℹ️  Kept {inspection_count} Quality Inspections")
        
        db.commit()
        
        print("\n" + "="*60)
        print("✅ CLEANUP COMPLETE!")
        print("="*60)
        print("\n📊 Final Counts:")
        print(f"   RFQs: {db.query(StorageRFQ).count()}")
        print(f"   Bids: {db.query(StorageBid).count()}")
        print(f"   Bookings: {db.query(StorageBooking).count()}")
        print(f"   Quality Inspections: {db.query(CropInspection).count()}")
        print()
        
    except Exception as e:
        db.rollback()
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    clean_rfqs_and_bookings()
