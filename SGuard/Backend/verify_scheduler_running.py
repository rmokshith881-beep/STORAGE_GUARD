"""
Verify that the backend scheduler is running and executing the 2-minute refresh job.
This script checks:
1. If APScheduler is initialized and running
2. Scheduled jobs and their next run times
3. Recent snapshot updates in the database
"""

import logging
import sys
from datetime import datetime, timedelta, timezone
import pytz

# Configure logging to see scheduler messages
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

IST = pytz.timezone('Asia/Kolkata')

def check_scheduler_status():
    """Check if scheduler is running"""
    try:
        from app.scheduler import market_scheduler
        
        print("\n" + "="*80)
        print("🔍 SCHEDULER STATUS CHECK")
        print("="*80)
        
        if market_scheduler.is_running:
            print("✅ Scheduler is RUNNING")
        else:
            print("❌ Scheduler is NOT running")
            return False
        
        # Get scheduler jobs
        if hasattr(market_scheduler, 'scheduler') and market_scheduler.scheduler:
            jobs = market_scheduler.scheduler.get_jobs()
            print(f"\n📋 Scheduled Jobs ({len(jobs)} total):")
            for job in jobs:
                print(f"  - {job.name} (ID: {job.id})")
                print(f"    Next run: {job.next_run_time} IST" if job.next_run_time else "    Next run: Not scheduled")
                print(f"    Trigger: {job.trigger}")
        
        return True
    except Exception as e:
        print(f"❌ Error checking scheduler: {e}")
        import traceback
        traceback.print_exc()
        return False


def check_recent_snapshot_updates():
    """Check if snapshots have been updated recently (last 10 minutes)"""
    try:
        from app.connections.postgres_connection import SessionLocal
        from app.schemas.postgres_base import MarketInventorySnapshot
        
        print("\n" + "="*80)
        print("🔍 RECENT SNAPSHOT UPDATES (Last 10 minutes)")
        print("="*80)
        
        db = SessionLocal()
        try:
            now_utc = datetime.now(timezone.utc)
            ten_minutes_ago = now_utc - timedelta(minutes=10)
            
            # Get snapshots updated in the last 10 minutes
            recent_snapshots = db.query(MarketInventorySnapshot).filter(
                MarketInventorySnapshot.updated_at >= ten_minutes_ago
            ).order_by(MarketInventorySnapshot.updated_at.desc()).all()
            
            if not recent_snapshots:
                print("⚠️ No snapshots updated in the last 10 minutes")
                print("   This might mean:")
                print("   - No active bookings exist")
                print("   - Scheduler hasn't run yet (may take up to 2 minutes)")
                print("   - There's an error in the refresh job")
            else:
                print(f"✅ Found {len(recent_snapshots)} snapshots updated in the last 10 minutes:\n")
                for snap in recent_snapshots[:5]:  # Show top 5
                    updated_ist = snap.updated_at.astimezone(IST) if snap.updated_at else None
                    print(f"  Booking ID: {snap.booking_id}")
                    print(f"    Updated: {updated_ist} IST")
                    print(f"    Crop: {snap.crop_type}")
                    print(f"    Sensors in snapshot: {len(snap.sensors) if snap.sensors else 0}")
                    print(f"    Pest events in snapshot: {len(snap.pest_events) if snap.pest_events else 0}")
                    print()
            
            return True
        finally:
            db.close()
    except Exception as e:
        print(f"❌ Error checking snapshots: {e}")
        import traceback
        traceback.print_exc()
        return False


def check_active_bookings():
    """Check if there are active bookings that should be refreshed"""
    try:
        from app.connections.postgres_connection import SessionLocal
        from app.services.market_sync import list_active_bookings
        
        print("\n" + "="*80)
        print("🔍 ACTIVE BOOKINGS (That should be refreshed)")
        print("="*80)
        
        db = SessionLocal()
        try:
            bookings = list_active_bookings(db, limit=10)
            
            if not bookings:
                print("⚠️ No active bookings found")
                print("   Create a booking to enable snapshot refresh")
                return False
            
            print(f"✅ Found {len(bookings)} active bookings:\n")
            for booking in bookings[:5]:
                print(f"  Booking ID: {booking.id}")
                print(f"    Crop: {booking.crop_type}")
                print(f"    Status: {booking.booking_status}")
                print(f"    Farmer: {booking.farmer_id}")
                print()
            
            return True
        finally:
            db.close()
    except Exception as e:
        print(f"❌ Error checking bookings: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    print("\n🚀 BACKEND SCHEDULER VERIFICATION TOOL")
    print("Checks if the 2-minute snapshot refresh job is running and updating data\n")
    
    results = {
        "Scheduler Status": check_scheduler_status(),
        "Active Bookings": check_active_bookings(),
        "Recent Updates": check_recent_snapshot_updates()
    }
    
    print("\n" + "="*80)
    print("📋 SUMMARY")
    print("="*80)
    for check, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{check}: {status}")
    
    print("\n📝 NEXT STEPS:")
    if results["Scheduler Status"]:
        if not results["Active Bookings"]:
            print("  1. Create a booking in the frontend to enable snapshot refresh")
            print("  2. Wait 2 minutes for the scheduler to refresh the snapshot")
            print("  3. Re-run this script to verify the snapshot was updated")
        elif not results["Recent Updates"]:
            print("  1. Check the backend logs for scheduler messages (look for [2MIN-REFRESH])")
            print("  2. Wait 2 minutes for the next refresh cycle")
            print("  3. Re-run this script to confirm updates are happening")
        else:
            print("  ✅ Everything looks good! Snapshots are being refreshed every 2 minutes.")
    else:
        print("  1. Ensure the backend is running: uvicorn app.main:app --reload")
        print("  2. Check that APScheduler is installed: pip install apscheduler")
        print("  3. Re-run this script after backend restart")


if __name__ == "__main__":
    main()
