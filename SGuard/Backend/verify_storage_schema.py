"""
Verify Storage Guard database schema is complete
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import text, inspect
from app.connections.postgres_connection import get_db

def verify_storage_guard_schema():
    """Verify all Storage Guard tables and columns exist"""
    db = next(get_db())
    inspector = inspect(db.bind)
    
    print("🔍 Verifying Storage Guard Database Schema...\n")
    
    # Define expected tables and critical columns
    expected_schema = {
        "storage_locations": ["id", "vendor_id", "total_capacity_kg", "available_capacity_kg", "price_per_kg_per_day"],
        "storage_bookings": ["id", "farmer_id", "location_id", "crop_type", "quantity_kg", "transport_required", "booking_status"],
        "transport_bookings": ["id", "booking_id", "farmer_id", "vendor_id"],
        "scheduled_inspections": ["id", "booking_id", "inspector_id", "scheduled_date"],
        "storage_rfqs": ["id", "farmer_id", "crop_type", "quantity_kg", "status"],
        "storage_bids": ["id", "rfq_id", "vendor_id", "location_id", "price_per_day"],
        "storage_jobs": ["id", "rfq_id", "bid_id", "booking_id", "status"],
        "storage_proofs": ["id", "job_id", "proof_type", "verified"],
        "sla_breaches": ["id", "booking_id", "breach_type", "severity"],
        "crop_inspections": ["id", "booking_id", "inspector_id", "grade"],
        "storage_certificates": ["id", "booking_id", "certificate_type", "status"],
        "iot_sensors": ["id", "location_id", "sensor_type", "status"],
        "sensor_readings": ["id", "sensor_id", "reading_time", "temperature", "humidity"],
        "pest_detections": ["id", "location_id", "pest_type", "severity"],
        "quality_tests": ["id", "booking_id", "test_date", "grade"],
        "quality_alerts": ["id", "booking_id", "alert_type", "severity"],
        "compliance_certificates": ["id", "booking_id", "certificate_type", "status"],
        "booking_payments": ["id", "booking_id", "amount", "payment_status"]
    }
    
    missing_tables = []
    missing_columns = {}
    
    for table_name, expected_columns in expected_schema.items():
        if table_name in inspector.get_table_names():
            print(f"✅ {table_name}")
            
            # Check columns
            actual_columns = [col['name'] for col in inspector.get_columns(table_name)]
            missing_cols = [col for col in expected_columns if col not in actual_columns]
            
            if missing_cols:
                missing_columns[table_name] = missing_cols
                print(f"   ⚠️  Missing columns: {', '.join(missing_cols)}")
            else:
                print(f"   ✓ All critical columns present")
        else:
            missing_tables.append(table_name)
            print(f"❌ {table_name} - TABLE MISSING")
    
    print("\n" + "="*60)
    if not missing_tables and not missing_columns:
        print("🎉 SUCCESS! All Storage Guard tables and columns are complete!")
        print("✅ Database is ready for production integration")
        return True
    else:
        if missing_tables:
            print(f"\n❌ Missing Tables ({len(missing_tables)}):")
            for table in missing_tables:
                print(f"   - {table}")
        
        if missing_columns:
            print(f"\n⚠️  Tables with Missing Columns ({len(missing_columns)}):")
            for table, cols in missing_columns.items():
                print(f"   - {table}: {', '.join(cols)}")
        
        print("\n⚠️  Please run the migration scripts to complete the schema")
        return False
    
    db.close()

if __name__ == "__main__":
    verify_storage_guard_schema()
