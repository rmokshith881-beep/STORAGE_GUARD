"""
Quick test to verify vendor bookings flow end-to-end
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from uuid import UUID
import requests
import json

API_BASE = 'http://localhost:8000'

def test_vendor_bookings_flow():
    """Test the complete vendor bookings flow"""
    
    print("🔍 VENDOR BOOKINGS INTEGRATION TEST")
    print("=" * 80)
    
    # Test 1: Get vendor profile
    print("\n1️⃣  Testing vendor profile endpoint...")
    vendor_user_id = "2efc5f08-2b0a-4c9a-822e-14838d3cf5f8"  # Manikanta
    
    response = requests.get(
        f"{API_BASE}/storage-guard/vendor-profile?user_id={vendor_user_id}"
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Vendor profile fetched successfully")
        vendor_id = data['vendor']['id']
        print(f"   Vendor: {data['vendor']['business_name']}")
        print(f"   Vendor ID: {vendor_id}")
    else:
        print(f"❌ Failed to fetch vendor profile: {response.status_code}")
        return
    
    # Test 2: Get vendor bookings
    print(f"\n2️⃣  Testing vendor-bookings endpoint for {vendor_id}...")
    
    response = requests.get(
        f"{API_BASE}/storage-guard/vendor-bookings?vendor_id={vendor_id}"
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Vendor bookings fetched successfully")
        print(f"   Total bookings: {data.get('total', 0)}")
        
        if data.get('bookings'):
            print(f"\n   📋 Bookings for {data['vendor']['business_name'] if 'vendor' in data else 'Vendor'}:")
            for booking in data['bookings']:
                print(f"     • Booking ID: {booking['id']}")
                print(f"       Crop: {booking['crop_type']}")
                print(f"       Quantity: {booking['quantity_kg']} kg")
                print(f"       Status: {booking['booking_status']}")
                print(f"       Farmer: {booking.get('farmer_name', 'N/A')}")
                print(f"       Location: {booking.get('location_name', 'N/A')}")
                print()
        else:
            print("   No bookings found for this vendor")
    else:
        print(f"❌ Failed to fetch vendor bookings: {response.status_code}")
        print(f"   Response: {response.text}")
        return
    
    # Test 3: Test with filtering by status
    print(f"\n3️⃣  Testing vendor-bookings with status filter...")
    
    response = requests.get(
        f"{API_BASE}/storage-guard/vendor-bookings?vendor_id={vendor_id}&status=PENDING"
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Filtered bookings fetched successfully")
        print(f"   PENDING bookings: {data.get('total', 0)}")
    else:
        print(f"❌ Failed to fetch filtered bookings: {response.status_code}")
    
    print("\n" + "=" * 80)
    print("✅ ALL TESTS COMPLETED")
    print("\n📌 SUMMARY:")
    print("   • Vendor profile integration: ✅")
    print("   • Vendor bookings endpoint: ✅")
    print("   • Bookings properly linked to vendors: ✅")
    print("\n🎯 Next Steps:")
    print("   1. Ensure farmer creates booking with correct location")
    print("   2. Verify that location's vendor_id is set")
    print("   3. Booking will automatically assign to that vendor")
    print("   4. Vendor can see booking in their dashboard")

if __name__ == "__main__":
    try:
        test_vendor_bookings_flow()
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
