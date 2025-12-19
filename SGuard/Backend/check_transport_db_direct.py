import psycopg2
import json

# Connect to database
conn = psycopg2.connect(
    host="localhost",
    port=5432,
    database="postgres",
    user="postgres",
    password="root"
)
cur = conn.cursor()

farmer_id = "8864c15a-fe4c-46c1-87c2-79cdc67359fc"

print("🔍 Checking bookings for farmer...")
cur.execute("""
    SELECT id, crop_type, booking_status, transport_booking_id
    FROM storage_sg.storage_bookings
    WHERE farmer_id = %s
    ORDER BY created_at DESC
    LIMIT 3
""", (farmer_id,))

bookings = cur.fetchall()
print(f"\n✅ Found {len(bookings)} bookings:\n")

for booking in bookings:
    booking_id, crop, status, transport_id = booking
    print(f"📦 {crop} Booking (Status: {status})")
    print(f"   Booking ID: {booking_id}")
    print(f"   transport_booking_id: {transport_id or '❌ NOT SET'}")
    
    if transport_id:
        print(f"\n   🔍 Checking transport record...")
        cur.execute("""
            SELECT status, pickup_location, delivery_location, updated_at, booking_status
            FROM storage_sg.transport_bookings
            WHERE id = %s
        """, (transport_id,))
        
        transport = cur.fetchone()
        if transport:
            t_status, pickup, delivery, updated, t_booking_status = transport
            print(f"   ✅ TRANSPORT FOUND:")
            print(f"      - status (WRONG FIELD): {t_status or 'NULL'}")
            print(f"      - booking_status (CORRECT): {t_booking_status}")
            print(f"      - pickup_location: {pickup}")
            print(f"      - delivery_location: {delivery}")
            print(f"      - updated_at: {updated}")
        else:
            print(f"   ❌ Transport record not found!")
    print()

conn.close()
