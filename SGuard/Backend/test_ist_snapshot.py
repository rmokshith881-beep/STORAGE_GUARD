"""
Test IST timezone conversion and IoT/pest data in snapshots
"""
from app.connections.postgres_connection import SessionLocal
from app.services.market_sync import upsert_snapshot, publish_snapshot_to_market
from app.connections.mongo_connection import get_mongo_db

db = SessionLocal()

print("=" * 60)
print("🔄 TESTING SNAPSHOT WITH IST + IOT/PEST DATA")
print("=" * 60)

# Get a booking
from app.schemas.postgres_base import StorageBooking
booking = db.query(StorageBooking).first()

if booking:
    print(f"\n📦 Testing with booking: {booking.id}")
    print(f"   Crop: {booking.crop_type}")
    print(f"   Location: {booking.location_id}")
    
    # Recreate snapshot to get latest IoT/pest
    print(f"\n🔄 Recreating snapshot with latest data...")
    snapshot_data = upsert_snapshot(db, str(booking.id), publish=False)
    
    if snapshot_data:
        print(f"\n✅ Snapshot created/updated:")
        print(f"   ID: {snapshot_data.get('id')}")
        print(f"   Status: {snapshot_data.get('status')}")
        
        # Check sensors
        sensors = snapshot_data.get('sensors', {})
        print(f"\n📊 IoT Sensors ({len(sensors)} types):")
        for sensor_type, data in sensors.items():
            print(f"   - {sensor_type}: {data.get('value')} {data.get('unit')}")
            print(f"     Reading time (IST): {data.get('reading_time')}")
        
        # Check pest events
        pests = snapshot_data.get('pest_events', [])
        print(f"\n🐛 Pest Detections ({len(pests)} events):")
        for i, pest in enumerate(pests[:3], 1):  # Show first 3
            print(f"   {i}. {pest.get('pest_type')} - {pest.get('severity')}")
            print(f"      Detected (IST): {pest.get('detected_at')}")
            print(f"      Confidence: {pest.get('confidence')}%")
        
        # Check metadata
        metadata = snapshot_data.get('snap_metadata', {})
        print(f"\n📝 Metadata:")
        print(f"   Last updated (IST): {metadata.get('last_updated')}")
        print(f"   Pest alerts: {metadata.get('pest_alert_active')}")
        print(f"   Certified: {snapshot_data.get('is_certified')}")
        
        # Publish to MongoDB
        print(f"\n🚀 Publishing to MarketConnect...")
        from app.schemas.postgres_base import MarketInventorySnapshot
        import uuid
        snap = db.query(MarketInventorySnapshot).filter(
            MarketInventorySnapshot.booking_id == uuid.UUID(str(booking.id))
        ).first()
        
        if snap:
            result = publish_snapshot_to_market(db, str(snap.id))
            if result['ok']:
                print(f"✅ Published successfully!")
                
                # Check MongoDB
                mongo_db = get_mongo_db()
                col = mongo_db.get_collection("market_listings")
                listing = col.find_one({"booking_id": str(booking.id)})
                
                if listing:
                    print(f"\n📄 MongoDB Listing:")
                    print(f"   Published at (IST): {listing.get('published_at')}")
                    print(f"   Sensors: {len(listing.get('sensors', {}))}")
                    print(f"   Pest events: {len(listing.get('pest_events', []))}")
            else:
                print(f"❌ Publish failed: {result.get('error')}")
    else:
        print("❌ Failed to create snapshot")
else:
    print("\n❌ No bookings found")

db.close()
print("\n" + "=" * 60)
