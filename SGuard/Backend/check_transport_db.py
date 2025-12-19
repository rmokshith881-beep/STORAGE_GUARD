"""
Check transport assignment via SQLAlchemy
"""
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session
import os
from dotenv import load_dotenv

# Load .env
load_dotenv()

db_user = os.getenv("DB_USER", "postgres")
db_password = os.getenv("DB_PASSWORD", "")
db_host = os.getenv("DB_HOST", "localhost")
db_port = os.getenv("DB_PORT", "5432")
db_name = os.getenv("DB_NAME", "agrihub_development")
db_schema = os.getenv("DB_SCHEMA", "public")

DATABASE_URL = f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"

try:
    engine = create_engine(DATABASE_URL, echo=False)
    
    with Session(engine) as session:
        # Get last vendor-confirmed booking
        result = session.execute(text("""
            SELECT 
                id, crop_type, quantity_kg, farmer_id, vendor_id, 
                booking_status, vendor_confirmed, vendor_confirmed_at,
                created_at, updated_at
            FROM storage_bookings
            WHERE vendor_confirmed = true
            ORDER BY updated_at DESC
            LIMIT 1
        """)).first()
        
        if not result:
            print("❌ No vendor-confirmed bookings found")
        else:
            print("\n" + "="*70)
            print("📋 LAST VENDOR-APPROVED BOOKING")
            print("="*70)
            cols = ['id', 'crop_type', 'quantity_kg', 'farmer_id', 'vendor_id', 'booking_status', 'vendor_confirmed', 'vendor_confirmed_at', 'created_at', 'updated_at']
            for col, val in zip(cols, result):
                print(f"{col:.<30} {val}")
            
            booking_id = result[0]
            farmer_id = result[3]
            
            # Check for transport
            print("\n" + "-"*70)
            print("🚗 TRANSPORT ASSIGNMENT")
            print("-"*70)
            
            transports = session.execute(text("""
                SELECT 
                    id, farmer_id, vendor_id, booking_status, payment_status,
                    pickup_location, delivery_location, crop_type, quantity_kg,
                    pickup_date, created_at
                FROM transport_bookings
                WHERE farmer_id = :farmer_id
                ORDER BY created_at DESC
                LIMIT 5
            """), {"farmer_id": str(farmer_id)}).fetchall()
            
            if not transports:
                print(f"❌ NO TRANSPORT FOUND FOR FARMER {farmer_id}")
            else:
                print(f"✅ Found {len(transports)} transport booking(s):\n")
                for idx, t in enumerate(transports, 1):
                    print(f"  [{idx}]")
                    print(f"      ID: {t[0]}")
                    print(f"      Status: {t[3]}")
                    print(f"      Payment: {t[4]}")
                    print(f"      Pickup: {t[5]}")
                    print(f"      Delivery: {t[6]}")
                    print(f"      Cargo: {t[7]} ({t[8]} kg)")
                    print(f"      Pickup Date: {t[9]}")
                    print(f"      Created: {t[10]}")
                    print()
            
            print("="*70)

except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
