"""
Check all timestamp fields in MarketInventorySnapshot table
"""
from app.schemas.postgres_base import MarketInventorySnapshot
from app.connections.postgres_connection import SessionLocal
from datetime import datetime
import pytz

db = SessionLocal()

print("=" * 80)
print("🕒 CHECKING ALL TIMESTAMPS IN MARKET_INVENTORY_SNAPSHOTS")
print("=" * 80)

snapshots = db.query(MarketInventorySnapshot).all()
print(f"\n📊 Total snapshots: {len(snapshots)}\n")

if snapshots:
    # Check first snapshot to see all fields
    snapshot = snapshots[0]
    print("🔍 SNAPSHOT STRUCTURE:")
    print(f"  ID: {snapshot.id}")
    print(f"  Booking ID: {snapshot.booking_id}")
    print(f"  Status: {snapshot.status}")
    print()
    
    # List all timestamp fields
    print("📅 TIMESTAMP FIELDS:")
    timestamp_fields = [
        'created_at',
        'updated_at', 
        'published_at',
        'last_synced_at'
    ]
    
    for field in timestamp_fields:
        if hasattr(snapshot, field):
            value = getattr(snapshot, field)
            if value:
                # Show both UTC and IST
                ist = pytz.timezone('Asia/Kolkata')
                if value.tzinfo is None:
                    # Naive datetime, assume UTC
                    utc_value = pytz.UTC.localize(value)
                else:
                    utc_value = value
                ist_value = utc_value.astimezone(ist)
                
                print(f"  {field}:")
                print(f"    UTC: {utc_value}")
                print(f"    IST: {ist_value}")
            else:
                print(f"  {field}: NULL")
        else:
            print(f"  {field}: Field doesn't exist")
    
    print("\n" + "=" * 80)
    print("📦 ALL SNAPSHOTS TIMESTAMPS:")
    print("=" * 80)
    
    for i, snap in enumerate(snapshots, 1):
        print(f"\n--- Snapshot {i} ---")
        print(f"ID: {snap.id}")
        print(f"Status: {snap.status}")
        
        for field in timestamp_fields:
            if hasattr(snap, field):
                value = getattr(snap, field)
                if value:
                    ist = pytz.timezone('Asia/Kolkata')
                    if value.tzinfo is None:
                        utc_value = pytz.UTC.localize(value)
                    else:
                        utc_value = value
                    ist_value = utc_value.astimezone(ist)
                    print(f"  {field}: {ist_value.strftime('%Y-%m-%d %H:%M:%S IST')}")
                else:
                    print(f"  {field}: NULL")

else:
    print("❌ No snapshots found in database")

db.close()

print("\n" + "=" * 80)
print("💡 NOTES:")
print("=" * 80)
print("""
Database stores timestamps in UTC (standard practice)
Display layer should convert to IST for India users

Fields that should exist:
- created_at: When snapshot was first created
- updated_at: When snapshot data was last modified
- published_at: When snapshot was sent to MarketConnect
- last_synced_at: When IoT/pest data was last reconciled
""")
