"""
Test the /vendor-bookings API endpoint
"""
import requests
import json

API_BASE = "http://localhost:8000"
vendor_id = "c701c4c0-ca29-44e4-925a-59a7f3d88192"

url = f"{API_BASE}/storage-guard/vendor-bookings?vendor_id={vendor_id}"

print("\n" + "="*80)
print(f"🔍 Testing API endpoint: {url}")
print("="*80)

try:
    response = requests.get(url, timeout=30)
    print(f"Status Code: {response.status_code}")
    print(f"Response Headers: {dict(response.headers)}\n")
    
    if response.status_code == 200:
        data = response.json()
        print(json.dumps(data, indent=2, default=str))
        
        if data.get('success') and data.get('bookings'):
            print(f"\n✅ API returned {len(data['bookings'])} bookings")
        else:
            print(f"\n❌ API returned success={data.get('success')} with bookings={len(data.get('bookings', []))}")
    else:
        print(f"❌ API Error: {response.text}")
    
    print("\n" + "="*80)

except Exception as e:
    print(f"❌ Request Error: {e}")
