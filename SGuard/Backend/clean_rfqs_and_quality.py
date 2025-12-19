"""
Clean RFQs and Quality Analysis from Database
Run this to start fresh with clean data
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from sqlalchemy.orm import Session
from app.connections.postgres_connection import get_db
from app.schemas import postgres_base as models

def clean_database():
    """Remove all RFQs, bookings, certificates, and quality analysis data"""
    db = next(get_db())
    
    try:
        print("🧹 Starting COMPLETE database cleanup...")
        print("=" * 60)
        
        # Count before deletion
        rfq_count = db.query(models.StorageRFQ).count()
        bid_count = db.query(models.StorageBid).count()
        booking_count = db.query(models.StorageBooking).count()
        certificate_count = db.query(models.StorageCertificate).count()
        inspection_count = db.query(models.CropInspection).count()
        
        print(f"\n📊 Current counts:")
        print(f"   - RFQs: {rfq_count}")
        print(f"   - Bids: {bid_count}")
        print(f"   - Bookings: {booking_count}")
        print(f"   - Certificates: {certificate_count}")
        print(f"   - Quality Inspections: {inspection_count}")
        
        if rfq_count == 0 and booking_count == 0 and inspection_count == 0:
            print("\n✅ Database is already clean!")
            return
        
        # Delete in correct order (respecting foreign keys)
        
        # 1. Delete certificates first (dependent on bookings)
        print(f"\n🗑️  Deleting {certificate_count} certificates...")
        deleted_certs = db.query(models.StorageCertificate).delete()
        db.commit()
        print(f"   ✅ Deleted {deleted_certs} certificates")
        
        # 2. Delete bookings
        print(f"\n🗑️  Deleting {booking_count} bookings...")
        deleted_bookings = db.query(models.StorageBooking).delete()
        db.commit()
        print(f"   ✅ Deleted {deleted_bookings} bookings")
        
        # 3. Delete bids (foreign key dependency on RFQs)
        print(f"\n🗑️  Deleting {bid_count} bids...")
        deleted_bids = db.query(models.StorageBid).delete()
        db.commit()
        print(f"   ✅ Deleted {deleted_bids} bids")
        
        # 4. Delete RFQs
        print(f"\n🗑️  Deleting {rfq_count} RFQs...")
        deleted_rfqs = db.query(models.StorageRFQ).delete()
        db.commit()
        print(f"   ✅ Deleted {deleted_rfqs} RFQs")
        
        # 5. Delete quality inspections
        print(f"\n🗑️  Deleting {inspection_count} quality inspections...")
        deleted_inspections = db.query(models.CropInspection).delete()
        db.commit()
        print(f"   ✅ Deleted {deleted_inspections} quality inspections")
        
        print("\n" + "=" * 60)
        print("✅ COMPLETE DATABASE CLEANUP FINISHED!")
        print("=" * 60)
        print("\n📊 Final counts:")
        print(f"   - RFQs: {db.query(models.StorageRFQ).count()}")
        print(f"   - Bids: {db.query(models.StorageBid).count()}")
        print(f"   - Bookings: {db.query(models.StorageBooking).count()}")
        print(f"   - Certificates: {db.query(models.StorageCertificate).count()}")
        print(f"   - Quality Inspections: {db.query(models.CropInspection).count()}")
        print("\n🎯 Database is now completely clean and ready for fresh testing!")
        print("🚀 You can now start from scratch with the complete flow!")
        
    except Exception as e:
        print(f"\n❌ Error during cleanup: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    print("\n⚠️  WARNING: This will delete ALL Storage Guard data:")
    print("   - All RFQs")
    print("   - All Bids")
    print("   - All Bookings")
    print("   - All Certificates")
    print("   - All Quality Inspections")
    print("\n   This is a COMPLETE RESET for fresh testing!")
    response = input("\nAre you sure you want to continue? (yes/no): ")
    
    if response.lower() == 'yes':
        clean_database()
    else:
        print("❌ Cleanup cancelled")
