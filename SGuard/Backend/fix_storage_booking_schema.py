"""
Fix StorageBooking table - Add all missing fields
"""
from sqlalchemy import text
from app.connections.postgres_connection import engine

def add_missing_fields():
    """Add all missing fields to storage_bookings table"""
    
    with engine.begin() as conn:
        fields_to_add = [
            ("ai_inspection_id", "UUID REFERENCES crop_inspections(id) ON DELETE SET NULL"),
            ("transport_required", "BOOLEAN DEFAULT FALSE"),
            ("transport_booking_id", "UUID REFERENCES transport_bookings(id) ON DELETE SET NULL"),
            ("vendor_confirmed", "BOOLEAN DEFAULT FALSE"),
            ("vendor_confirmed_at", "TIMESTAMP WITH TIME ZONE"),
            ("rejection_reason", "TEXT"),
        ]
        
        print("🔧 Adding missing fields to storage_bookings table...")
        print()
        
        for field_name, field_def in fields_to_add:
            try:
                # Check if field exists
                check_query = text(f"""
                    SELECT column_name 
                    FROM information_schema.columns 
                    WHERE table_name = 'storage_bookings' 
                    AND column_name = '{field_name}'
                """)
                
                result = conn.execute(check_query)
                exists = result.fetchone()
                
                if exists:
                    print(f"   ✅ {field_name} - already exists")
                    continue
                
                # Add the field
                alter_query = text(f"""
                    ALTER TABLE public.storage_bookings 
                    ADD COLUMN {field_name} {field_def}
                """)
                
                conn.execute(alter_query)
                print(f"   ✅ {field_name} - ADDED")
                
            except Exception as e:
                print(f"   ❌ {field_name} - Error: {e}")
                raise
        
        print()
        print("✅ All fields added successfully!")

if __name__ == "__main__":
    print("="*70)
    print("FIXING STORAGE_BOOKINGS TABLE SCHEMA")
    print("="*70)
    print()
    
    add_missing_fields()
    
    print()
    print("🎉 Schema fix complete! Restart your backend server.")
    print("="*70)
