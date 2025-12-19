"""
Create all Storage Guard tables that are missing in the database
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import text
from app.connections.postgres_connection import get_db

def create_storage_guard_tables():
    """Create all missing Storage Guard tables"""
    db = next(get_db())
    
    try:
        print("🏗️  Creating Storage Guard tables...")
        
        # 1. Storage RFQs table
        print("\n1️⃣ Creating storage_rfqs table...")
        try:
            db.execute(text("""
                CREATE TABLE IF NOT EXISTS storage_rfqs (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    farmer_id UUID REFERENCES users(id) ON DELETE SET NULL,
                    crop_type VARCHAR(120) NOT NULL,
                    quantity_kg INTEGER NOT NULL,
                    duration_days INTEGER NOT NULL,
                    storage_type VARCHAR(64),
                    required_date TIMESTAMP WITH TIME ZONE,
                    location_preference VARCHAR(255),
                    status VARCHAR(32) DEFAULT 'pending',
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
                );
            """))
            print("   ✅ storage_rfqs table created")
        except Exception as e:
            print(f"   ⚠️  storage_rfqs: {str(e)}")
        
        # 2. Storage Bids table
        print("\n2️⃣ Creating storage_bids table...")
        try:
            db.execute(text("""
                CREATE TABLE IF NOT EXISTS storage_bids (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    rfq_id UUID REFERENCES storage_rfqs(id) ON DELETE CASCADE,
                    vendor_id UUID REFERENCES vendors(id) ON DELETE SET NULL,
                    location_id UUID REFERENCES storage_locations(id) ON DELETE SET NULL,
                    price_per_day NUMERIC(12, 2) NOT NULL,
                    total_price NUMERIC(12, 2),
                    bid_notes TEXT,
                    status VARCHAR(32) DEFAULT 'pending',
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
                );
            """))
            print("   ✅ storage_bids table created")
        except Exception as e:
            print(f"   ⚠️  storage_bids: {str(e)}")
        
        # 3. Storage Jobs table
        print("\n3️⃣ Creating storage_jobs table...")
        try:
            db.execute(text("""
                CREATE TABLE IF NOT EXISTS storage_jobs (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    rfq_id UUID REFERENCES storage_rfqs(id) ON DELETE SET NULL,
                    bid_id UUID REFERENCES storage_bids(id) ON DELETE SET NULL,
                    booking_id UUID REFERENCES storage_bookings(id) ON DELETE SET NULL,
                    vendor_id UUID REFERENCES vendors(id) ON DELETE SET NULL,
                    farmer_id UUID REFERENCES users(id) ON DELETE SET NULL,
                    status VARCHAR(32) DEFAULT 'pending',
                    job_notes TEXT,
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
                );
            """))
            print("   ✅ storage_jobs table created")
        except Exception as e:
            print(f"   ⚠️  storage_jobs: {str(e)}")
        
        # 4. Storage Proofs table
        print("\n4️⃣ Creating storage_proofs table...")
        try:
            db.execute(text("""
                CREATE TABLE IF NOT EXISTS storage_proofs (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    job_id UUID REFERENCES storage_jobs(id) ON DELETE CASCADE,
                    proof_type VARCHAR(64),
                    file_url TEXT,
                    notes TEXT,
                    submitted_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                    verified BOOLEAN DEFAULT FALSE,
                    verified_at TIMESTAMP WITH TIME ZONE,
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
                );
            """))
            print("   ✅ storage_proofs table created")
        except Exception as e:
            print(f"   ⚠️  storage_proofs: {str(e)}")
        
        # 5. SLA Breaches table
        print("\n5️⃣ Creating sla_breaches table...")
        try:
            db.execute(text("""
                CREATE TABLE IF NOT EXISTS sla_breaches (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    booking_id UUID REFERENCES storage_bookings(id) ON DELETE CASCADE,
                    job_id UUID REFERENCES storage_jobs(id) ON DELETE SET NULL,
                    breach_type VARCHAR(64),
                    severity VARCHAR(32),
                    description TEXT,
                    detected_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                    resolved BOOLEAN DEFAULT FALSE,
                    resolved_at TIMESTAMP WITH TIME ZONE,
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
                );
            """))
            print("   ✅ sla_breaches table created")
        except Exception as e:
            print(f"   ⚠️  sla_breaches: {str(e)}")
        
        # 6. Crop Inspections table
        print("\n6️⃣ Creating crop_inspections table...")
        try:
            db.execute(text("""
                CREATE TABLE IF NOT EXISTS crop_inspections (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    booking_id UUID REFERENCES storage_bookings(id) ON DELETE CASCADE,
                    inspector_id UUID REFERENCES users(id) ON DELETE SET NULL,
                    inspection_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                    inspection_type VARCHAR(64),
                    grade VARCHAR(16),
                    quality_score NUMERIC(5, 2),
                    findings TEXT,
                    photos JSON,
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
                );
            """))
            print("   ✅ crop_inspections table created")
        except Exception as e:
            print(f"   ⚠️  crop_inspections: {str(e)}")
        
        # 7. Storage Certificates table
        print("\n7️⃣ Creating storage_certificates table...")
        try:
            db.execute(text("""
                CREATE TABLE IF NOT EXISTS storage_certificates (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    booking_id UUID REFERENCES storage_bookings(id) ON DELETE CASCADE,
                    certificate_type VARCHAR(64),
                    certificate_number VARCHAR(128),
                    issued_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                    expiry_date TIMESTAMP WITH TIME ZONE,
                    file_url TEXT,
                    status VARCHAR(32) DEFAULT 'active',
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
                );
            """))
            print("   ✅ storage_certificates table created")
        except Exception as e:
            print(f"   ⚠️  storage_certificates: {str(e)}")
        
        # 8. Quality Alerts table
        print("\n8️⃣ Creating quality_alerts table...")
        try:
            db.execute(text("""
                CREATE TABLE IF NOT EXISTS quality_alerts (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    booking_id UUID REFERENCES storage_bookings(id) ON DELETE CASCADE,
                    sensor_id UUID REFERENCES iot_sensors(id) ON DELETE SET NULL,
                    alert_type VARCHAR(64),
                    severity VARCHAR(32),
                    message TEXT,
                    triggered_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                    acknowledged BOOLEAN DEFAULT FALSE,
                    acknowledged_at TIMESTAMP WITH TIME ZONE,
                    resolved BOOLEAN DEFAULT FALSE,
                    resolved_at TIMESTAMP WITH TIME ZONE,
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
                );
            """))
            print("   ✅ quality_alerts table created")
        except Exception as e:
            print(f"   ⚠️  quality_alerts: {str(e)}")
        
        # 9. Pest Detection table
        print("\n9️⃣ Creating pest_detections table...")
        try:
            db.execute(text("""
                CREATE TABLE IF NOT EXISTS pest_detections (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    location_id UUID REFERENCES storage_locations(id) ON DELETE CASCADE,
                    booking_id UUID REFERENCES storage_bookings(id) ON DELETE SET NULL,
                    pest_type VARCHAR(128),
                    confidence_score NUMERIC(5, 2),
                    image_url TEXT,
                    detected_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                    severity VARCHAR(32),
                    action_taken TEXT,
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
                );
            """))
            print("   ✅ pest_detections table created")
        except Exception as e:
            print(f"   ⚠️  pest_detections: {str(e)}")
        
        # Commit all changes
        db.commit()
        print("\n✅ All Storage Guard tables created successfully!")
        print("🎉 Database is ready for Storage Guard integration!")
        
    except Exception as e:
        db.rollback()
        print(f"\n❌ Error creating tables: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    create_storage_guard_tables()
