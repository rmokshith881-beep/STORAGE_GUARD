"""
Debug RFQ visibility for vendors
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import text
from app.connections.postgres_connection import get_db

def debug_rfqs():
    """Debug RFQ visibility"""
    db = next(get_db())
    
    try:
        print("🔍 RFQ VISIBILITY DEBUG\n")
        
        # 1. All RFQs
        print("1️⃣  All RFQs:")
        rfqs = db.execute(text("""
            SELECT id, crop, storage_type, status, created_at
            FROM storage_rfq
            ORDER BY created_at DESC;
        """)).fetchall()
        
        print(f"   Total RFQs: {len(rfqs)}")
        for rfq in rfqs:
            print(f"   • Crop: {rfq[1]}, Type: {rfq[2]}, Status: {rfq[3]}")
        
        # 2. All vendor location types
        print("\n2️⃣  Vendor Location Types:")
        vendor_types = db.execute(text("""
            SELECT v.business_name, sl.type
            FROM vendors v
            JOIN storage_locations sl ON v.id = sl.vendor_id;
        """)).fetchall()
        
        for name, loc_type in vendor_types:
            print(f"   • {name}: {loc_type}")
        
        # 3. Check matching
        print("\n3️⃣  Matching Analysis:")
        print(f"   RFQ storage types: {[r[2] for r in rfqs]}")
        print(f"   Location types: {[v[1] for v in vendor_types]}")
        
        # Find matches
        rfq_types = set(r[2] for r in rfqs)
        loc_types = set(v[1] for v in vendor_types)
        
        print(f"\n   Exact matches: {rfq_types & loc_types}")
        print(f"   No match: {rfq_types - loc_types}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    debug_rfqs()
