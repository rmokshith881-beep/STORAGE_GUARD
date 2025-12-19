"""
Check if Market Snapshots exist in database
"""
from app.schemas.postgres_base import MarketInventorySnapshot
from app.connections.postgres_connection import SessionLocal

db = SessionLocal()

print("=" * 60)
print("🔍 CHECKING DATABASE FOR MARKET SNAPSHOTS")
print("=" * 60)

snapshots = db.query(MarketInventorySnapshot).all()
print(f"\n📊 Total snapshots in database: {len(snapshots)}")

if snapshots:
    # Group by status
    published = [s for s in snapshots if s.status == 'published']
    ready = [s for s in snapshots if s.status == 'ready_to_publish']
    draft = [s for s in snapshots if s.status == 'draft']
    
    print(f"\n📈 Breakdown:")
    print(f"  ✅ Published: {len(published)}")
    print(f"  ⏳ Ready to Publish: {len(ready)}")
    print(f"  📝 Draft: {len(draft)}")
    
    print(f"\n📦 Recent snapshots:")
    for s in snapshots[:5]:
        print(f"  - ID: {s.id}")
        print(f"    Booking: {s.booking_id}")
        print(f"    Status: {s.status}")
        print(f"    Created: {s.created_at}")
        if s.published_at:
            print(f"    Published: {s.published_at}")
        print()
else:
    print("\n❌ No snapshots found!")
    print("\n💡 This means:")
    print("  - No bookings have been completed yet")
    print("  - OR snapshot creation is not working")
    print("  - Run a test booking to create first snapshot")

db.close()
