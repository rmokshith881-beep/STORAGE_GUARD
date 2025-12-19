"""
Manually trigger snapshot publishing to test
"""
from app.connections.postgres_connection import SessionLocal
from app.services.market_sync import list_snapshots_by_status, publish_snapshot_to_market

db = SessionLocal()

print("=" * 60)
print("🚀 MANUAL SNAPSHOT PUBLISH TEST")
print("=" * 60)

# Get ready snapshots
snapshots = list_snapshots_by_status(db, "ready_to_publish", limit=10)
print(f"\n📦 Found {len(snapshots)} snapshots with status 'ready_to_publish'")

if snapshots:
    for i, snapshot in enumerate(snapshots, 1):
        print(f"\n--- Snapshot {i} ---")
        print(f"ID: {snapshot.id}")
        print(f"Booking: {snapshot.booking_id}")
        print(f"Status: {snapshot.status}")
        print(f"Created: {snapshot.created_at}")
        
        # Try to publish
        print(f"\n🚀 Attempting to publish...")
        result = publish_snapshot_to_market(db, str(snapshot.id))
        
        if result["ok"]:
            print(f"✅ SUCCESS! Published to MarketConnect")
            print(f"   Listing ID: {result.get('listing_id')}")
        else:
            print(f"❌ FAILED: {result.get('error')}")
else:
    print("\n✅ No snapshots to publish (all done!)")

db.close()
print("\n" + "=" * 60)
