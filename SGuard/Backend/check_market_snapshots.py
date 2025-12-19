"""
Check Market Snapshot Publishing Status
"""
import requests
import json

API_BASE = "http://localhost:8000"

# Get all snapshots
resp = requests.get(f"{API_BASE}/storage-guard/market-snapshots")
print("=" * 60)
print("📊 MARKET SNAPSHOT STATUS")
print("=" * 60)

if resp.status_code == 200:
    data = resp.json()
    snapshots = data.get('snapshots', [])
    
    print(f"\n✅ API Response: {resp.status_code}")
    print(f"📦 Total Snapshots: {data.get('total', 0)}")
    
    # Count by status
    published = [s for s in snapshots if s.get('status') == 'published']
    ready = [s for s in snapshots if s.get('status') == 'ready_to_publish']
    draft = [s for s in snapshots if s.get('status') == 'draft']
    
    print(f"\n📈 Breakdown:")
    print(f"  - Published: {len(published)}")
    print(f"  - Ready to Publish: {len(ready)}")
    print(f"  - Draft: {len(draft)}")
    
    if published:
        print(f"\n✅ Latest Published Snapshot:")
        latest = published[0]
        print(f"  ID: {latest.get('id')}")
        print(f"  Booking ID: {latest.get('booking_id')}")
        print(f"  Status: {latest.get('status')}")
        print(f"  Published At: {latest.get('published_at')}")
        print(f"  Market Listing ID: {latest.get('market_listing_id')}")
        
    if ready:
        print(f"\n⏳ Snapshots Waiting to Publish: {len(ready)}")
        
else:
    print(f"❌ API Error: {resp.status_code}")
    print(resp.text)

print("\n" + "=" * 60)
print("💡 WHAT ARE MARKET SNAPSHOTS?")
print("=" * 60)
print("""
Market Snapshots = Live inventory data sent to MarketConnect

Purpose:
1️⃣  AUTOMATED SELLING: When storage is complete, your crops appear
   automatically in the marketplace for buyers to see

2️⃣  REAL-TIME DATA: Buyers see:
   - Crop type, quantity, quality grade
   - Current storage condition (IoT sensor data)
   - Pest detection status
   - Certificate information
   - Storage location

3️⃣  AUTO-SYNC: Scheduler publishes snapshots every 15 minutes
   - Picks up 'ready_to_publish' snapshots
   - Sends to MarketConnect API
   - Updates status to 'published'
   - Creates market listing for buyers

4️⃣  RECONCILIATION: Every 30 minutes, re-syncs published snapshots
   with latest IoT/pest data so buyers always see current info

Flow:
Booking → Storage → Quality Check → Certificate → Snapshot Created
→ Auto-Publish (15min) → Appears in MarketConnect → Buyers See It
""")
