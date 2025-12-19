import requests

farmer_id = "3adbe862-1fbb-4d3f-8cc3-bdcc29c49de8"  # Replace with actual farmer ID
url = f"http://localhost:8000/storage-guard/inventory?farmer_id={farmer_id}"

response = requests.get(url)
data = response.json()

print(f"Total inventory items: {data.get('count', 0)}\n")

for i, item in enumerate(data.get('inventory', [])):
    print(f"\nInventory Item {i+1}:")
    print(f"  Booking ID: {item['booking_id']}")
    print(f"  Crop: {item['crop_type']}")
    print(f"  Location ID: {item['location_id']}")
    
    iot = item.get('iot_latest')
    if iot:
        print(f"  IoT Sensors: {len(iot)}")
        for sensor in iot:
            print(f"    - {sensor['sensor_type']}: {sensor['value']} {sensor['unit']} at {sensor['reading_time']}")
    else:
        print(f"  IoT Sensors: None")
