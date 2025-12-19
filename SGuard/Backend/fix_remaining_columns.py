"""
Fix remaining missing columns in Storage Guard tables
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import text
from app.connections.postgres_connection import get_db

def fix_remaining_columns():
    """Add remaining missing columns"""
    db = next(get_db())
    
    try:
        print("🔧 Fixing remaining missing columns...\n")
        
        # 1. Fix storage_jobs
        print("1️⃣ Adding columns to storage_jobs...")
        db.execute(text("""
            ALTER TABLE storage_jobs 
            ADD COLUMN IF NOT EXISTS bid_id UUID REFERENCES storage_bids(id) ON DELETE SET NULL;
        """))
        db.execute(text("""
            ALTER TABLE storage_jobs 
            ADD COLUMN IF NOT EXISTS booking_id UUID REFERENCES storage_bookings(id) ON DELETE SET NULL;
        """))
        print("   ✅ storage_jobs fixed")
        
        # 2. Fix storage_proofs
        print("\n2️⃣ Adding columns to storage_proofs...")
        db.execute(text("""
            ALTER TABLE storage_proofs 
            ADD COLUMN IF NOT EXISTS verified BOOLEAN DEFAULT FALSE;
        """))
        print("   ✅ storage_proofs fixed")
        
        # 3. Fix crop_inspections
        print("\n3️⃣ Adding columns to crop_inspections...")
        db.execute(text("""
            ALTER TABLE crop_inspections 
            ADD COLUMN IF NOT EXISTS booking_id UUID REFERENCES storage_bookings(id) ON DELETE CASCADE;
        """))
        db.execute(text("""
            ALTER TABLE crop_inspections 
            ADD COLUMN IF NOT EXISTS inspector_id UUID REFERENCES users(id) ON DELETE SET NULL;
        """))
        print("   ✅ crop_inspections fixed")
        
        # 4. Fix storage_certificates
        print("\n4️⃣ Adding columns to storage_certificates...")
        db.execute(text("""
            ALTER TABLE storage_certificates 
            ADD COLUMN IF NOT EXISTS certificate_type VARCHAR(64);
        """))
        db.execute(text("""
            ALTER TABLE storage_certificates 
            ADD COLUMN IF NOT EXISTS status VARCHAR(32) DEFAULT 'active';
        """))
        print("   ✅ storage_certificates fixed")
        
        # 5. Fix pest_detections
        print("\n5️⃣ Adding columns to pest_detections...")
        db.execute(text("""
            ALTER TABLE pest_detections 
            ADD COLUMN IF NOT EXISTS severity VARCHAR(32);
        """))
        print("   ✅ pest_detections fixed")
        
        # 6. Fix quality_alerts
        print("\n6️⃣ Adding columns to quality_alerts...")
        db.execute(text("""
            ALTER TABLE quality_alerts 
            ADD COLUMN IF NOT EXISTS booking_id UUID REFERENCES storage_bookings(id) ON DELETE CASCADE;
        """))
        print("   ✅ quality_alerts fixed")
        
        db.commit()
        print("\n✅ All missing columns have been added!")
        print("🎉 Storage Guard database is now 100% complete!")
        
    except Exception as e:
        db.rollback()
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    fix_remaining_columns()
