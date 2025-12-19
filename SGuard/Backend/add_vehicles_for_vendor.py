"""
Add Vehicles for Specific Vendor
"""

import requests

API_BASE = "http://localhost:8000"
VENDOR_ID = "2efc5f08-2b0a-4c9a-822e-14838d3cf5f8"

def add_vehicles():
    print(f"\n🚛 Adding vehicles for vendor: {VENDOR_ID}")
    
    vehicles = [
        {
            "vendor_id": VENDOR_ID,
            "vehicle_type": "Truck",
            "vehicle_number": "AP-09-XY-7890",
            "driver_name": "Ramesh Kumar",
            "driver_phone": "9988776655",
            "capacity_kg": 5000.0
        },
        {
            "vendor_id": VENDOR_ID,
            "vehicle_type": "Mini Truck",
            "vehicle_number": "AP-10-AB-3456",
            "driver_name": "Vijay Reddy",
            "driver_phone": "9988776656",
            "capacity_kg": 3000.0
        },
        {
            "vendor_id": VENDOR_ID,
            "vehicle_type": "Tempo",
            "vehicle_number": "AP-11-CD-6789",
            "driver_name": "Sunil Babu",
            "driver_phone": "9988776657",
            "capacity_kg": 2500.0
        }
    ]
    
    for vehicle in vehicles:
        print(f"\n➕ Adding {vehicle['vehicle_number']}...")
        response = requests.post(
            f"{API_BASE}/storage-guard/vendor-vehicles",
            json=vehicle
        )
        
        if response.ok:
            print(f"✅ Added: {vehicle['vehicle_number']} - {vehicle['vehicle_type']}")
            print(f"   Driver: {vehicle['driver_name']} ({vehicle['driver_phone']})")
        else:
            error = response.json()
            print(f"❌ Error: {error.get('detail', 'Unknown error')}")
    
    # Verify
    print(f"\n🔍 Verifying vehicles...")
    response = requests.get(f"{API_BASE}/storage-guard/vendor-vehicles?vendor_id={VENDOR_ID}")
    
    if response.ok:
        data = response.json()
        vehicles = data.get('vehicles', [])
        print(f"\n✅ Total vehicles: {len(vehicles)}")
        for v in vehicles:
            print(f"   • {v['vehicle_number']} - {v['vehicle_type']} ({v['status']})")
    else:
        print(f"❌ Failed to verify: {response.status_code}")

if __name__ == "__main__":
    add_vehicles()
