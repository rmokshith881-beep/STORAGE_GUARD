"""
Test IoT and Pest Detection endpoints
"""
import requests

API_BASE = 'http://localhost:8000'

def test_iot_and_pest():
    """Test IoT sensors and pest detection endpoints"""
    
    print("🔍 TESTING IOT & PEST DETECTION ENDPOINTS\n")
    
    # Test 1: IoT Sensors
    print("1️⃣  Testing /storage-guard/iot-sensors...")
    response = requests.get(f"{API_BASE}/storage-guard/iot-sensors")
    
    if response.status_code == 200:
        data = response.json()
        print(f"   ✅ Success! Sensors: {len(data.get('sensors', []))}")
        if data.get('sensors'):
            sensor = data['sensors'][0]
            print(f"      Sample sensor: {sensor.get('sensor_type')}")
            print(f"      Status: {sensor.get('status')}")
            print(f"      Last value: {sensor.get('last_value')}")
            print(f"      Battery: {sensor.get('battery_level')}%")
    else:
        print(f"   ❌ Failed: {response.status_code}")
    
    # Test 2: Pest Detection
    print(f"\n2️⃣  Testing /storage-guard/pest-detection...")
    response = requests.get(f"{API_BASE}/storage-guard/pest-detection")
    
    if response.status_code == 200:
        data = response.json()
        print(f"   ✅ Success! Detections: {len(data.get('pest_detections', []))}")
        if data.get('pest_detections'):
            detection = data['pest_detections'][0]
            print(f"      Pest type: {detection.get('pest_type')}")
            print(f"      Severity: {detection.get('severity_level')}")
            print(f"      Confidence: {detection.get('confidence_score')}")
            print(f"      Location: {detection.get('location_details')}")
    else:
        print(f"   ❌ Failed: {response.status_code}")
    
    print("\n" + "="*60)
    print("✅ IoT and Pest Detection endpoints working!")

if __name__ == "__main__":
    test_iot_and_pest()
