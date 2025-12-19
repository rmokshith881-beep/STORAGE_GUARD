"""
Check and populate IoT sensors and pest detection data
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import text
from app.connections.postgres_connection import get_db
import uuid
from datetime import datetime, timedelta
import random

def check_and_populate_iot_data():
    """Check IoT sensors and pest detection tables"""
    db = next(get_db())
    
    try:
        print("🔍 Checking IoT Sensors and Pest Detection...\n")
        
        # 1. Check IoT Sensors
        sensor_count = db.execute(text("SELECT COUNT(*) FROM iot_sensors;")).scalar()
        print(f"1️⃣  IoT Sensors: {sensor_count}")
        
        # 2. Check Sensor Readings
        reading_count = db.execute(text("SELECT COUNT(*) FROM sensor_readings;")).scalar()
        print(f"2️⃣  Sensor Readings: {reading_count}")
        
        # 3. Check Pest Detections
        pest_count = db.execute(text("SELECT COUNT(*) FROM pest_detections;")).scalar()
        print(f"3️⃣  Pest Detections: {pest_count}")
        
        if sensor_count == 0:
            print("\n⚠️  No IoT sensors found. Creating sample sensors...")
            
            # Get storage locations
            locations = db.execute(text("""
                SELECT id, name FROM storage_locations LIMIT 3;
            """)).fetchall()
            
            if not locations:
                print("   ❌ No storage locations found. Please create locations first.")
                return
            
            sensor_types = ['temperature', 'humidity', 'CO2', 'gas']
            
            for location in locations:
                loc_id, loc_name = location
                for sensor_type in sensor_types:
                    sensor_id = str(uuid.uuid4())
                    db.execute(text("""
                        INSERT INTO iot_sensors 
                        (id, location_id, sensor_type, sensor_id, manufacturer, model, status, battery_level, installation_date, created_at)
                        VALUES 
                        (:id, :loc_id, :sensor_type, :sensor_id, :manufacturer, :model, :status, :battery, :install_date, :created_at)
                    """), {
                        "id": sensor_id,
                        "loc_id": loc_id,
                        "sensor_type": sensor_type,
                        "sensor_id": f"SENSOR-{sensor_type.upper()}-{str(uuid.uuid4())[:8]}",
                        "manufacturer": "AgriTech Solutions",
                        "model": f"AT-{sensor_type.upper()}-2024",
                        "status": "active",
                        "battery": random.uniform(75, 100),
                        "install_date": datetime.utcnow() - timedelta(days=random.randint(30, 365)),
                        "created_at": datetime.utcnow()
                    })
                    
                    # Create recent readings for this sensor
                    for i in range(5):
                        reading_time = datetime.utcnow() - timedelta(minutes=i*15)
                        
                        if sensor_type == 'temperature':
                            value = random.uniform(2, 8)  # Cold storage temp
                            unit = '°C'
                        elif sensor_type == 'humidity':
                            value = random.uniform(60, 85)
                            unit = '%'
                        elif sensor_type == 'CO2':
                            value = random.uniform(300, 600)
                            unit = 'ppm'
                        else:  # gas
                            value = random.uniform(0, 50)
                            unit = 'ppm'
                        
                        db.execute(text("""
                            INSERT INTO sensor_readings
                            (id, sensor_id, reading_value, reading_unit, reading_time, created_at)
                            VALUES
                            (:id, :sensor_id, :value, :unit, :reading_time, :created_at)
                        """), {
                            "id": str(uuid.uuid4()),
                            "sensor_id": sensor_id,
                            "value": value,
                            "unit": unit,
                            "reading_time": reading_time,
                            "created_at": reading_time
                        })
            
            db.commit()
            print(f"   ✅ Created {len(locations) * len(sensor_types)} sensors with readings")
        
        if pest_count == 0:
            print("\n⚠️  No pest detections found. Creating sample detections...")
            
            locations = db.execute(text("""
                SELECT id, name FROM storage_locations LIMIT 2;
            """)).fetchall()
            
            if locations:
                pest_types = ['rodents', 'insects', 'birds']
                detection_methods = ['camera', 'trap', 'manual_inspection']
                severity_levels = ['low', 'medium', 'high']
                
                for i in range(5):
                    location = random.choice(locations)
                    detected_at = datetime.utcnow() - timedelta(hours=random.randint(1, 72))
                    
                    db.execute(text("""
                        INSERT INTO pest_detections
                        (id, location_id, pest_type, detection_method, severity_level, 
                         confidence_score, location_details, detected_at, created_at)
                        VALUES
                        (:id, :loc_id, :pest_type, :method, :severity, :confidence, 
                         :details, :detected_at, :created_at)
                    """), {
                        "id": str(uuid.uuid4()),
                        "loc_id": location[0],
                        "pest_type": random.choice(pest_types),
                        "method": random.choice(detection_methods),
                        "severity": random.choice(severity_levels),
                        "confidence": random.uniform(0.7, 0.99),
                        "details": f"Zone {random.randint(1, 10)}, Aisle {chr(65 + random.randint(0, 5))}",
                        "detected_at": detected_at,
                        "created_at": detected_at
                    })
                
                db.commit()
                print(f"   ✅ Created 5 sample pest detections")
        
        # Final count
        print("\n📊 FINAL STATUS:")
        sensor_count = db.execute(text("SELECT COUNT(*) FROM iot_sensors;")).scalar()
        reading_count = db.execute(text("SELECT COUNT(*) FROM sensor_readings;")).scalar()
        pest_count = db.execute(text("SELECT COUNT(*) FROM pest_detections;")).scalar()
        
        print(f"   IoT Sensors: {sensor_count}")
        print(f"   Sensor Readings: {reading_count}")
        print(f"   Pest Detections: {pest_count}")
        
        if sensor_count > 0 and pest_count > 0:
            print("\n✅ IoT and Pest Detection data ready!")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    check_and_populate_iot_data()
