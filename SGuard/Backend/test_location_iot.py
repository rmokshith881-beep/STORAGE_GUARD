"""
Test location-aware IoT sensors and pest detection endpoints
"""
import requests
import json

API_BASE = "http://localhost:8000"
FARMER_ID = "f1"  # Test farmer ID

def test_iot_sensors():
    """Test IoT sensors endpoint with farmer_id filter"""
    print("=" * 80)
    print("🔬 Testing IoT Sensors (Location-Grouped)")
    print("=" * 80)
    
    url = f"{API_BASE}/storage-guard/iot-sensors"
    params = {"farmer_id": FARMER_ID}
    
    response = requests.get(url, params=params)
    print(f"\n📡 GET {url}?farmer_id={FARMER_ID}")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\n✅ Response structure:")
        print(f"  - success: {data.get('success')}")
        print(f"  - total_locations: {data.get('total_locations')}")
        print(f"  - locations count: {len(data.get('locations', []))}")
        
        if data.get('locations'):
            for idx, location in enumerate(data['locations'], 1):
                print(f"\n📍 Location {idx}:")
                print(f"  - ID: {location.get('location_id')}")
                print(f"  - Name: {location.get('location_name')}")
                print(f"  - Address: {location.get('location_address')}")
                print(f"  - Type: {location.get('location_type')}")
                print(f"  - Sensors: {len(location.get('sensors', []))}")
                
                if location.get('sensors'):
                    for sensor in location['sensors']:
                        print(f"    • {sensor.get('sensor_type')}: {sensor.get('last_value')} {sensor.get('reading_unit')} ({sensor.get('status')})")
                        if sensor.get('alert_triggered'):
                            print(f"      ⚠️ ALERT TRIGGERED")
    else:
        print(f"❌ Error: {response.text}")
    
    return response.status_code == 200

def test_pest_detection():
    """Test pest detection endpoint with farmer_id filter"""
    print("\n" + "=" * 80)
    print("🐛 Testing Pest Detection (Location-Grouped)")
    print("=" * 80)
    
    url = f"{API_BASE}/storage-guard/pest-detection"
    params = {"farmer_id": FARMER_ID}
    
    response = requests.get(url, params=params)
    print(f"\n📡 GET {url}?farmer_id={FARMER_ID}")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\n✅ Response structure:")
        print(f"  - success: {data.get('success')}")
        print(f"  - total_locations: {data.get('total_locations')}")
        print(f"  - locations count: {len(data.get('locations', []))}")
        
        if data.get('locations'):
            for idx, location in enumerate(data['locations'], 1):
                print(f"\n📍 Location {idx}:")
                print(f"  - ID: {location.get('location_id')}")
                print(f"  - Name: {location.get('location_name')}")
                print(f"  - Total detections: {location.get('total_detections')}")
                print(f"  - Unresolved: {location.get('unresolved_count')}")
                print(f"  - Critical: {location.get('critical_count')}")
                print(f"  - High: {location.get('high_count')}")
                
                if location.get('detections'):
                    for detection in location['detections']:
                        severity = detection.get('severity', 'unknown')
                        icon = "🔴" if severity == "critical" else "🟠" if severity == "high" else "🟡" if severity == "medium" else "🟢"
                        print(f"    {icon} {detection.get('pest_name')}: {detection.get('confidence')}% confidence ({severity})")
                        print(f"       Detected: {detection.get('detected_at')}")
                        print(f"       Action: {detection.get('recommended_action')}")
    else:
        print(f"❌ Error: {response.text}")
    
    return response.status_code == 200

def test_without_filter():
    """Test endpoints without farmer_id to see all locations"""
    print("\n" + "=" * 80)
    print("🌍 Testing WITHOUT farmer_id filter (all locations)")
    print("=" * 80)
    
    # IoT Sensors
    response = requests.get(f"{API_BASE}/storage-guard/iot-sensors")
    if response.status_code == 200:
        data = response.json()
        print(f"\n📡 IoT Sensors (all): {data.get('total_locations')} locations")
        for loc in data.get('locations', []):
            print(f"  - {loc.get('location_name')}: {len(loc.get('sensors', []))} sensors")
    
    # Pest Detection
    response = requests.get(f"{API_BASE}/storage-guard/pest-detection")
    if response.status_code == 200:
        data = response.json()
        print(f"\n🐛 Pest Detection (all): {data.get('total_locations')} locations")
        for loc in data.get('locations', []):
            print(f"  - {loc.get('location_name')}: {loc.get('total_detections')} detections")

if __name__ == "__main__":
    print("🚀 Testing Location-Aware IoT System")
    print("=" * 80)
    
    try:
        # Test with farmer_id filter
        iot_ok = test_iot_sensors()
        pest_ok = test_pest_detection()
        
        # Test without filter
        test_without_filter()
        
        # Summary
        print("\n" + "=" * 80)
        print("📊 Test Summary")
        print("=" * 80)
        print(f"IoT Sensors: {'✅ PASS' if iot_ok else '❌ FAIL'}")
        print(f"Pest Detection: {'✅ PASS' if pest_ok else '❌ FAIL'}")
        
        if iot_ok and pest_ok:
            print("\n🎉 All tests passed! Location-aware IoT system is working correctly.")
        else:
            print("\n⚠️ Some tests failed. Check the errors above.")
            
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Cannot connect to backend. Make sure the server is running on localhost:8000")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
