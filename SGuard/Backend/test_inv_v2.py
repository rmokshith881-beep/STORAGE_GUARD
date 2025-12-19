import requests
import json

farmer_id = "8864c15a-fe4c-46c1-87c2-79cdc67359fc"
url = f"http://localhost:8000/storage-guard/inventory?farmer_id={farmer_id}"

print(f"Calling: {url}\n")
response = requests.get(url)
data = response.json()

print(f"Total inventory items: {data.get('count', 0)}\n")

for i, item in enumerate(data.get('inventory', [])):
    print(f"\n=== Inventory Item {i+1} ===")
    print(f"Booking ID: {item['booking_id']}")
    print(f"Crop: {item['crop_type']}")
    print(f"Location ID: {item['location_id']}")
    
    iot = item.get('iot_latest')
    if iot and isinstance(iot, list):
        print(f"IoT Sensors ({len(iot)} sensors):")
        for sensor in iot:
            print(f"  {sensor['sensor_type']}: {sensor['value']} {sensor['unit']}")
    else:
        print(f"IoT Sensors: {iot}")

print("\n\nFull JSON:")
print(json.dumps(data, indent=2))
