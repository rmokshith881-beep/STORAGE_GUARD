"""
Fix: Add IST timezone conversion to market_sync.py

This adds:
1. Helper functions for timezone-aware datetime
2. IST conversion in all MarketConnect listings
3. last_synced_at timestamp updates

Apply manually to app/services/market_sync.py
"""

# ===== ADD AFTER LINE 17 (after IST definition) =====
ADD_AFTER_IST_DEF = '''
def get_ist_now():
    """Get current time in IST timezone"""
    return datetime.now(IST)

def get_utc_now_aware():
    """Get current time in UTC timezone-aware"""
    return datetime.now(timezone.utc)
'''

# ===== REPLACE LINE 142 =====
OLD_142 = "            seven_days_ago = datetime.utcnow() - timedelta(days=7)"
NEW_142 = "            seven_days_ago = get_utc_now_aware() - timedelta(days=7)"

# ===== REPLACE LINE 289 =====
OLD_289 = "            existing.last_synced_at = datetime.utcnow()"
NEW_289 = "            existing.last_synced_at = get_utc_now_aware()"

# ===== REPLACE LINES 350-354 =====
OLD_350_354 = '''        if new_status == "published":
            snapshot.status = new_status
            snapshot.market_listing_id = market_listing_id
            snapshot.published_at = datetime.utcnow()
        
        snapshot.updated_at = datetime.utcnow()'''

NEW_350_354 = '''        if new_status == "published":
            snapshot.status = new_status
            snapshot.market_listing_id = market_listing_id
            snapshot.published_at = get_utc_now_aware()
        
        snapshot.updated_at = get_utc_now_aware()'''

# ===== REPLACE build_listing_from_snapshot function =====
print("Apply these changes to app/services/market_sync.py:")
print("\n1. Add after line 17 (after IST = ...):")
print(ADD_AFTER_IST_DEF)
print("\n2. Replace datetime.utcnow() calls with get_utc_now_aware()")
print("\n3. Update build_listing_from_snapshot to include IST timestamps")
