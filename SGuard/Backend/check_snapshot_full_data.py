"""
Direct SQL query to check snapshot timestamps
"""
from app.connections.postgres_connection import engine
import pandas as pd

query = """
SELECT 
    id,
    booking_id,
    status,
    crop_type,
    quantity_kg,
    quality_score,
    has_pest_alerts,
    pest_count,
    is_certified,
    created_at,
    updated_at,
    published_at,
    last_synced_at,
    sensors::text as sensors_json,
    pest_events::text as pest_events_json
FROM market_inventory_snapshots
ORDER BY created_at DESC;
"""

print("=" * 100)
print("🔍 MARKET INVENTORY SNAPSHOTS - FULL DATA CHECK")
print("=" * 100)

df = pd.read_sql(query, engine)

if len(df) > 0:
    print(f"\n✅ Found {len(df)} snapshots\n")
    
    # Show basic info
    print("📊 BASIC INFO:")
    for idx, row in df.iterrows():
        print(f"\n--- Snapshot {idx+1} ---")
        print(f"  ID: {row['id']}")
        print(f"  Booking: {row['booking_id']}")
        print(f"  Status: {row['status']}")
        print(f"  Crop: {row['crop_type']} ({row['quantity_kg']} kg)")
        print(f"  Quality Score: {row['quality_score']}")
        print(f"  Has Pest Alerts: {row['has_pest_alerts']}")
        print(f"  Pest Count: {row['pest_count']}")
        print(f"  Is Certified: {row['is_certified']}")
        
    print("\n" + "=" * 100)
    print("⏰ TIMESTAMPS (as stored in DB):")
    print("=" * 100)
    for idx, row in df.iterrows():
        print(f"\nSnapshot {idx+1} ({row['status']}):")
        print(f"  Created:    {row['created_at']}")
        print(f"  Updated:    {row['updated_at']}")
        print(f"  Published:  {row['published_at']}")
        print(f"  Last Sync:  {row['last_synced_at']}")
    
    print("\n" + "=" * 100)
    print("📡 SENSOR DATA:")
    print("=" * 100)
    for idx, row in df.iterrows():
        print(f"\nSnapshot {idx+1}:")
        print(f"  {row['sensors_json'][:200] if row['sensors_json'] else 'No sensor data'}")
    
    print("\n" + "=" * 100)
    print("🐛 PEST EVENTS:")
    print("=" * 100)
    for idx, row in df.iterrows():
        print(f"\nSnapshot {idx+1}:")
        print(f"  {row['pest_events_json'][:200] if row['pest_events_json'] else 'No pest events'}")
        
else:
    print("\n❌ No snapshots found!")

print("\n" + "=" * 100)
