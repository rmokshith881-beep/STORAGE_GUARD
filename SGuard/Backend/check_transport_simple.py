"""
Check transport assignment - direct DB query
"""
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime

# Connection details
conn_params = {
    'host': 'localhost',
    'port': 5432,
    'database': 'agrihub_development',
    'user': 'postgres',
    'password': 'postgres'
}

try:
    conn = psycopg2.connect(**conn_params)
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    
    # Get the most recent vendor-confirmed booking
    cursor.execute("""
        SELECT 
            id, crop_type, quantity_kg, farmer_id, vendor_id, 
            booking_status, vendor_confirmed, vendor_confirmed_at,
            created_at, updated_at, transport_booking_id
        FROM storage_sg.storage_bookings
        WHERE vendor_confirmed = true
        ORDER BY updated_at DESC
        LIMIT 1
    """)
    
    booking = cursor.fetchone()
    
    if not booking:
        print("❌ No vendor-confirmed bookings found")
    else:
        print("\n" + "="*70)
        print("📋 LAST VENDOR-APPROVED BOOKING")
        print("="*70)
        for key, value in booking.items():
            print(f"{key:.<30} {value}")
        
        # Check for transport bookings
        print("\n" + "-"*70)
        print("🚗 TRANSPORT ASSIGNMENT")
        print("-"*70)
        
        cursor.execute("""
            SELECT 
                id, farmer_id, vendor_id, booking_status, payment_status,
                pickup_location, delivery_location, crop_type, quantity_kg,
                pickup_date, created_at
            FROM storage_sg.transport_bookings
            WHERE farmer_id = %s
            ORDER BY created_at DESC
            LIMIT 5
        """, (booking['farmer_id'],))
        
        transports = cursor.fetchall()
        
        if not transports:
            print("❌ NO TRANSPORT ASSIGNED FOR THIS FARMER")
        else:
            print(f"✅ Found {len(transports)} transport booking(s):\n")
            for idx, transport in enumerate(transports, 1):
                print(f"  [{idx}] Transport ID: {transport['id']}")
                print(f"      Status: {transport['booking_status']}")
                print(f"      Payment: {transport['payment_status']}")
                print(f"      Pickup: {transport['pickup_location']}")
                print(f"      Delivery: {transport['delivery_location']}")
                print(f"      Crop: {transport['crop_type']} ({transport['quantity_kg']} kg)")
                print(f"      Pickup Date: {transport['pickup_date']}")
                print(f"      Created: {transport['created_at']}")
                print()
        
        # Check if booking has transport_booking_id
        print("-"*70)
        if booking['transport_booking_id']:
            print(f"✅ Booking linked to transport: {booking['transport_booking_id']}")
        else:
            print("⚠️ Booking does NOT have transport_booking_id linked")
        
        print("\n" + "="*70)
    
    cursor.close()
    conn.close()
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
