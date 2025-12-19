"""
Test RFQ endpoint with improved matching
"""
import requests

API_BASE = 'http://localhost:8000'

def test_rfq_matching():
    """Test RFQ matching with vendor"""
    
    print("🔍 TESTING RFQ MATCHING\n")
    
    # Vendor ID: Manikanta storage facilities
    vendor_id = "c701c4c0-ca29-44e4-925a-59a7f3d88192"
    
    print(f"Testing with vendor_id: {vendor_id}")
    print("Vendor has: cold_storage")
    print("RFQs have: COLD, DRY\n")
    
    # Test RFQ endpoint
    response = requests.get(
        f"{API_BASE}/storage-guard/rfqs?vendor_id={vendor_id}&status=OPEN"
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ RFQ endpoint returned successfully")
        print(f"   Total RFQs: {data.get('total', 0)}")
        print(f"   Displayed: {data.get('displayed', 0)}")
        
        if data.get('rfqs'):
            print(f"\n   📋 Matching RFQs:")
            for rfq in data['rfqs']:
                print(f"     • Crop: {rfq.get('crop')}")
                print(f"       Type: {rfq.get('storage_type')}")
                print(f"       Qty: {rfq.get('quantity_kg')} kg")
                print(f"       Status: {rfq.get('status')}")
                print()
        else:
            print("   ⚠️  No matching RFQs found")
    else:
        print(f"❌ Failed: {response.status_code}")
        print(f"   {response.text}")

if __name__ == "__main__":
    test_rfq_matching()
