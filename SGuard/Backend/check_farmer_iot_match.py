"""
Check farmer bookings and match them with IoT sensor locations
"""
import requests
import sys
sys.path.insert(0, 'c:/Users/ee/OneDrive/Desktop/SGuard/Backend')

from app.connections.postgres_connection import SessionLocal
from app.schemas import postgres_base as models

API_BASE = "http://localhost:8000"

# Use the app's database connection
db = SessionLocal()

try:
    # Get sample farmer and location from bookings
    booking = db.query(models.StorageBooking).first()
    
    if booking:
        farmer_id = str(booking.farmer_id)
        location_id = str(booking.location_id)
        
        print("=" * 80)
        print(f"Sample Farmer from Database:")
        print("=" * 80)
        print(f"Farmer ID: {farmer_id}")
        print(f"Location ID: {location_id}")
        print(f"Crop: {booking.crop_type}")
        print(f"Quantity: {booking.quantity_kg} kg")
        print()
        
        # Now test with this farmer_id
        print("=" * 80)
        print(f"Testing IoT Sensors with farmer_id={farmer_id}:")
        print("=" * 80)
        response = requests.get(f"{API_BASE}/storage-guard/iot-sensors", params={"farmer_id": farmer_id})
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Locations returned: {len(data.get('locations', []))}")
            for loc in data.get('locations', []):
                print(f"  - {loc.get('location_name')}: {len(loc.get('sensors', []))} sensors")
                for sensor in loc.get('sensors', [])[:2]:  # Show first 2
                    print(f"      • {sensor.get('sensor_type')}: {sensor.get('last_value')} {sensor.get('reading_unit')}")
        else:
            print(f"Error: {response.text}")
        
        print()
        print("=" * 80)
        print(f"Testing Pest Detection with farmer_id={farmer_id}:")
        print("=" * 80)
        response = requests.get(f"{API_BASE}/storage-guard/pest-detection", params={"farmer_id": farmer_id})
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Locations returned: {len(data.get('locations', []))}")
            for loc in data.get('locations', []):
                print(f"  - {loc.get('location_name')}: {loc.get('total_detections')} detections")
                for det in loc.get('detections', [])[:2]:  # Show first 2
                    print(f"      • {det.get('pest_name')}: {det.get('confidence')}% ({det.get('severity')})")
        else:
            print(f"Error: {response.text}")
            
    else:
        print("No bookings found in database")
    
    # Check location_id of sensors
    print()
    print("=" * 80)
    print("IoT Sensors in Database:")
    print("=" * 80)
    sensors = db.query(models.IoTSensor).limit(10).all()
    for sensor in sensors:
        print(f"Location: {sensor.location_id}, Sensor: {sensor.sensor_type}, Status: {sensor.status}")
    
    print()
    print("=" * 80)
    print("Pest Detections in Database:")
    print("=" * 80)
    pests = db.query(models.PestDetection).limit(10).all()
    for pest in pests:
        print(f"Location: {pest.location_id}, Pest: {pest.pest_type}, Severity: {pest.severity}")

finally:
    db.close()
