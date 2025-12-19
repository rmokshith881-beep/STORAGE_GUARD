from app.connections.postgres_connection import get_db
from app.schemas import postgres_base as models

db = next(get_db())

# Get all bookings and their locations
bookings = db.query(models.StorageBooking).all()

for b in bookings:
    if b.location_id:
        print(f"\nBooking: {b.crop_type} at Location: {b.location_id}")
        
        # Get all sensors at this location
        sensors = db.query(models.IoTSensor).filter(
            models.IoTSensor.location_id == b.location_id
        ).all()
        
        print(f"  Total sensors: {len(sensors)}")
        
        # Group by sensor type to find duplicates
        sensor_types = {}
        for sensor in sensors:
            if sensor.sensor_type not in sensor_types:
                sensor_types[sensor.sensor_type] = []
            sensor_types[sensor.sensor_type].append(sensor)
        
        # Show duplicates
        for sensor_type, sensor_list in sensor_types.items():
            print(f"  - {sensor_type}: {len(sensor_list)} sensor(s)")
            if len(sensor_list) > 1:
                print(f"    ⚠️ DUPLICATE! {len(sensor_list)} sensors of type '{sensor_type}'")
                for s in sensor_list:
                    print(f"       ID: {s.id}, Device: {s.device_id}")
