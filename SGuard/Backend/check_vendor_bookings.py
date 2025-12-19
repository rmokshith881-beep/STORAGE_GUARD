"""
Check what bookings the backend returns for the vendor
"""
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session
import os
from dotenv import load_dotenv
import json

load_dotenv()

db_user = os.getenv("DB_USER", "postgres")
db_password = os.getenv("DB_PASSWORD", "")
db_host = os.getenv("DB_HOST", "localhost")
db_port = os.getenv("DB_PORT", "5432")
db_name = os.getenv("DB_NAME", "agrihub_development")

DATABASE_URL = f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"

try:
    engine = create_engine(DATABASE_URL, echo=False)
    
    with Session(engine) as session:
        vendor_id = "c701c4c0-ca29-44e4-925a-59a7f3d88192"
        
        # Get all bookings for this vendor
        result = session.execute(text("""
            SELECT 
                id, crop_type, quantity_kg, duration_days, farmer_id,
                booking_status, vendor_confirmed, created_at, updated_at,
                total_price, payment_status
            FROM storage_bookings
            WHERE vendor_id = :vendor_id
            ORDER BY created_at DESC
        """), {"vendor_id": vendor_id}).fetchall()
        
        print("\n" + "="*80)
        print(f"📋 ALL BOOKINGS FOR VENDOR {vendor_id}")
        print("="*80)
        
        if not result:
            print("❌ No bookings found for this vendor")
        else:
            print(f"✅ Found {len(result)} bookings:\n")
            for idx, booking in enumerate(result, 1):
                print(f"  [{idx}] ID: {booking[0]}")
                print(f"      Crop: {booking[1]} ({booking[2]} kg)")
                print(f"      Duration: {booking[3]} days")
                print(f"      Status: {booking[5]}")
                print(f"      Vendor Confirmed: {booking[6]}")
                print(f"      Payment Status: {booking[10]}")
                print(f"      Total Price: ₹{booking[9]}")
                print(f"      Created: {booking[7]}")
                print()
        
        print("="*80)

except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
