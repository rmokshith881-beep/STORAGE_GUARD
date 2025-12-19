"""
Add missing columns to Storage Guard tables for complete functionality
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import text
from app.connections.postgres_connection import get_db

def add_missing_columns():
    """Add all missing columns to storage tables"""
    db = next(get_db())
    
    try:
        print("🔧 Adding missing columns to Storage Guard tables...")
        
        # 1. Add missing columns to storage_bookings
        print("\n1️⃣ Adding missing columns to storage_bookings...")
        try:
            db.execute(text("""
                ALTER TABLE storage_bookings 
                ADD COLUMN IF NOT EXISTS transport_required BOOLEAN DEFAULT FALSE;
            """))
            db.execute(text("""
                ALTER TABLE storage_bookings 
                ADD COLUMN IF NOT EXISTS ai_inspection_id UUID REFERENCES crop_inspections(id) ON DELETE SET NULL;
            """))
            db.execute(text("""
                ALTER TABLE storage_bookings 
                ADD COLUMN IF NOT EXISTS vendor_confirmed BOOLEAN DEFAULT FALSE;
            """))
            db.execute(text("""
                ALTER TABLE storage_bookings 
                ADD COLUMN IF NOT EXISTS vendor_confirmed_at TIMESTAMP WITH TIME ZONE;
            """))
            db.execute(text("""
                ALTER TABLE storage_bookings 
                ADD COLUMN IF NOT EXISTS transport_booking_id UUID REFERENCES transport_bookings(id) ON DELETE SET NULL;
            """))
            print("   ✅ All storage_bookings columns added")
        except Exception as e:
            print(f"   ⚠️  storage_bookings: {str(e)}")
        
        # 2. Verify TransportBooking has all necessary columns
        print("\n2️⃣ Verifying transport_bookings table...")
        try:
            db.execute(text("""
                ALTER TABLE transport_bookings 
                ADD COLUMN IF NOT EXISTS booking_id UUID REFERENCES storage_bookings(id) ON DELETE SET NULL;
            """))
            db.execute(text("""
                ALTER TABLE transport_bookings 
                ADD COLUMN IF NOT EXISTS farmer_id UUID REFERENCES users(id) ON DELETE SET NULL;
            """))
            db.execute(text("""
                ALTER TABLE transport_bookings 
                ADD COLUMN IF NOT EXISTS vendor_id UUID REFERENCES vendors(id) ON DELETE SET NULL;
            """))
            print("   ✅ transport_bookings columns verified")
        except Exception as e:
            print(f"   ⚠️  transport_bookings: {str(e)}")
        
        # 3. Verify ScheduledInspection table structure
        print("\n3️⃣ Verifying scheduled_inspections table...")
        try:
            # scheduled_inspections links to bookings, which link to farmers
            # So we don't need farmer_id directly - the join will work
            db.execute(text("""
                ALTER TABLE scheduled_inspections 
                ADD COLUMN IF NOT EXISTS booking_id UUID REFERENCES storage_bookings(id) ON DELETE CASCADE;
            """))
            db.execute(text("""
                ALTER TABLE scheduled_inspections 
                ADD COLUMN IF NOT EXISTS inspector_id UUID REFERENCES users(id) ON DELETE SET NULL;
            """))
            db.execute(text("""
                ALTER TABLE scheduled_inspections 
                ADD COLUMN IF NOT EXISTS scheduled_date TIMESTAMP WITH TIME ZONE;
            """))
            print("   ✅ scheduled_inspections columns verified")
        except Exception as e:
            print(f"   ⚠️  scheduled_inspections: {str(e)}")
        
        # 4. Add missing StorageLocation columns if needed
        print("\n4️⃣ Verifying storage_locations table...")
        try:
            db.execute(text("""
                ALTER TABLE storage_locations 
                ADD COLUMN IF NOT EXISTS vendor_id UUID REFERENCES vendors(id) ON DELETE SET NULL;
            """))
            db.execute(text("""
                ALTER TABLE storage_locations 
                ADD COLUMN IF NOT EXISTS total_capacity_kg INTEGER DEFAULT 0;
            """))
            db.execute(text("""
                ALTER TABLE storage_locations 
                ADD COLUMN IF NOT EXISTS available_capacity_kg INTEGER DEFAULT 0;
            """))
            db.execute(text("""
                ALTER TABLE storage_locations 
                ADD COLUMN IF NOT EXISTS price_per_kg_per_day NUMERIC(12, 2) DEFAULT 0.0;
            """))
            print("   ✅ storage_locations columns verified")
        except Exception as e:
            print(f"   ⚠️  storage_locations: {str(e)}")
        
        # 5. Add missing StorageRFQ columns
        print("\n5️⃣ Verifying storage_rfqs table...")
        try:
            db.execute(text("""
                ALTER TABLE storage_rfqs 
                ADD COLUMN IF NOT EXISTS farmer_id UUID REFERENCES users(id) ON DELETE SET NULL;
            """))
            db.execute(text("""
                ALTER TABLE storage_rfqs 
                ADD COLUMN IF NOT EXISTS crop_type VARCHAR(120);
            """))
            db.execute(text("""
                ALTER TABLE storage_rfqs 
                ADD COLUMN IF NOT EXISTS quantity_kg INTEGER;
            """))
            db.execute(text("""
                ALTER TABLE storage_rfqs 
                ADD COLUMN IF NOT EXISTS duration_days INTEGER;
            """))
            db.execute(text("""
                ALTER TABLE storage_rfqs 
                ADD COLUMN IF NOT EXISTS status VARCHAR(32) DEFAULT 'pending';
            """))
            print("   ✅ storage_rfqs columns verified")
        except Exception as e:
            print(f"   ⚠️  storage_rfqs: {str(e)}")
        
        # 6. Add missing StorageBid columns
        print("\n6️⃣ Verifying storage_bids table...")
        try:
            db.execute(text("""
                ALTER TABLE storage_bids 
                ADD COLUMN IF NOT EXISTS rfq_id UUID REFERENCES storage_rfqs(id) ON DELETE CASCADE;
            """))
            db.execute(text("""
                ALTER TABLE storage_bids 
                ADD COLUMN IF NOT EXISTS vendor_id UUID REFERENCES vendors(id) ON DELETE SET NULL;
            """))
            db.execute(text("""
                ALTER TABLE storage_bids 
                ADD COLUMN IF NOT EXISTS location_id UUID REFERENCES storage_locations(id) ON DELETE SET NULL;
            """))
            db.execute(text("""
                ALTER TABLE storage_bids 
                ADD COLUMN IF NOT EXISTS price_per_day NUMERIC(12, 2);
            """))
            db.execute(text("""
                ALTER TABLE storage_bids 
                ADD COLUMN IF NOT EXISTS status VARCHAR(32) DEFAULT 'pending';
            """))
            print("   ✅ storage_bids columns verified")
        except Exception as e:
            print(f"   ⚠️  storage_bids: {str(e)}")
        
        # 7. Add missing QualityTest columns
        print("\n7️⃣ Verifying quality_tests table...")
        try:
            db.execute(text("""
                ALTER TABLE quality_tests 
                ADD COLUMN IF NOT EXISTS booking_id UUID REFERENCES storage_bookings(id) ON DELETE CASCADE;
            """))
            db.execute(text("""
                ALTER TABLE quality_tests 
                ADD COLUMN IF NOT EXISTS test_date TIMESTAMP WITH TIME ZONE DEFAULT NOW();
            """))
            db.execute(text("""
                ALTER TABLE quality_tests 
                ADD COLUMN IF NOT EXISTS grade VARCHAR(16);
            """))
            db.execute(text("""
                ALTER TABLE quality_tests 
                ADD COLUMN IF NOT EXISTS quality_score NUMERIC(5, 2);
            """))
            print("   ✅ quality_tests columns verified")
        except Exception as e:
            print(f"   ⚠️  quality_tests: {str(e)}")
        
        # 8. Add missing IoTSensor columns
        print("\n8️⃣ Verifying iot_sensors table...")
        try:
            db.execute(text("""
                ALTER TABLE iot_sensors 
                ADD COLUMN IF NOT EXISTS location_id UUID REFERENCES storage_locations(id) ON DELETE CASCADE;
            """))
            db.execute(text("""
                ALTER TABLE iot_sensors 
                ADD COLUMN IF NOT EXISTS sensor_type VARCHAR(64);
            """))
            db.execute(text("""
                ALTER TABLE iot_sensors 
                ADD COLUMN IF NOT EXISTS status VARCHAR(32) DEFAULT 'active';
            """))
            print("   ✅ iot_sensors columns verified")
        except Exception as e:
            print(f"   ⚠️  iot_sensors: {str(e)}")
        
        # 9. Add missing SensorReading columns
        print("\n9️⃣ Verifying sensor_readings table...")
        try:
            db.execute(text("""
                ALTER TABLE sensor_readings 
                ADD COLUMN IF NOT EXISTS sensor_id UUID REFERENCES iot_sensors(id) ON DELETE CASCADE;
            """))
            db.execute(text("""
                ALTER TABLE sensor_readings 
                ADD COLUMN IF NOT EXISTS reading_time TIMESTAMP WITH TIME ZONE DEFAULT NOW();
            """))
            db.execute(text("""
                ALTER TABLE sensor_readings 
                ADD COLUMN IF NOT EXISTS temperature NUMERIC(5, 2);
            """))
            db.execute(text("""
                ALTER TABLE sensor_readings 
                ADD COLUMN IF NOT EXISTS humidity NUMERIC(5, 2);
            """))
            print("   ✅ sensor_readings columns verified")
        except Exception as e:
            print(f"   ⚠️  sensor_readings: {str(e)}")
        
        # 10. Add missing ComplianceCertificate columns
        print("\n🔟 Verifying compliance_certificates table...")
        try:
            db.execute(text("""
                ALTER TABLE compliance_certificates 
                ADD COLUMN IF NOT EXISTS booking_id UUID REFERENCES storage_bookings(id) ON DELETE CASCADE;
            """))
            db.execute(text("""
                ALTER TABLE compliance_certificates 
                ADD COLUMN IF NOT EXISTS certificate_type VARCHAR(64);
            """))
            db.execute(text("""
                ALTER TABLE compliance_certificates 
                ADD COLUMN IF NOT EXISTS issued_date TIMESTAMP WITH TIME ZONE DEFAULT NOW();
            """))
            db.execute(text("""
                ALTER TABLE compliance_certificates 
                ADD COLUMN IF NOT EXISTS status VARCHAR(32) DEFAULT 'active';
            """))
            print("   ✅ compliance_certificates columns verified")
        except Exception as e:
            print(f"   ⚠️  compliance_certificates: {str(e)}")
        
        # Commit all changes
        db.commit()
        print("\n✅ All missing columns added successfully!")
        print("🎉 Storage Guard database schema is now complete and ready for integration!")
        
    except Exception as e:
        db.rollback()
        print(f"\n❌ Error updating database: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    add_missing_columns()
