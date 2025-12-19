#!/usr/bin/env python3
"""
COMPREHENSIVE SYSTEM CHECK
Verify all tables, relationships, and data flow
"""
import os
import sys
from datetime import datetime, timezone
from uuid import UUID

# Add parent directory to path
sys.path.insert(0, os.path.dirname(__file__))

from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

from app.connections.postgres_connection import SessionLocal, engine
from app.schemas import postgres_base as models

def print_section(title):
    print(f"\n{'='*80}")
    print(f"  {title}")
    print(f"{'='*80}\n")

def check_tables():
    """Check all tables in database"""
    print_section("1. DATABASE TABLES")
    
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    
    print(f"✅ Total tables: {len(tables)}\n")
    
    # Key tables for StorageGuard
    key_tables = [
        'storage_booking',
        'transport_booking',
        'market_inventory_snapshot',
        'crop_inspection',
        'iot_sensor',
        'sensor_reading',
        'pest_detection',
        'compliance_certificate',
        'storage_certificate'
    ]
    
    for table in key_tables:
        if table in tables:
            cols = inspector.get_columns(table)
            print(f"  ✅ {table.upper()}: {len(cols)} columns")
            for col in cols[:5]:  # Show first 5 columns
                print(f"     - {col['name']}: {col['type']}")
            if len(cols) > 5:
                print(f"     ... and {len(cols) - 5} more columns")
        else:
            print(f"  ❌ {table.upper()}: MISSING")

def check_relationships():
    """Check key relationships"""
    print_section("2. KEY RELATIONSHIPS")
    
    db = SessionLocal()
    
    try:
        # Count records in key tables
        booking_count = db.query(models.StorageBooking).count()
        transport_count = db.query(models.TransportBooking).count()
        snapshot_count = db.query(models.MarketInventorySnapshot).count()
        inspection_count = db.query(models.CropInspection).count()
        sensor_count = db.query(models.IoTSensor).count()
        pest_count = db.query(models.PestDetection).count()
        cert_count = db.query(models.ComplianceCertificate).count()
        storage_cert_count = db.query(models.StorageCertificate).count()
        
        print(f"📊 Record Counts:")
        print(f"  - StorageBooking: {booking_count}")
        print(f"  - TransportBooking: {transport_count}")
        print(f"  - MarketInventorySnapshot: {snapshot_count}")
        print(f"  - CropInspection: {inspection_count}")
        print(f"  - IoTSensor: {sensor_count}")
        print(f"  - SensorReading: {db.query(models.SensorReading).count()}")
        print(f"  - PestDetection: {pest_count}")
        print(f"  - ComplianceCertificate: {cert_count}")
        print(f"  - StorageCertificate: {storage_cert_count}")
        
        # Check booking → transport relationships
        print(f"\n📍 Booking → Transport Relationships:")
        bookings_with_transport = db.query(models.StorageBooking).filter(
            models.StorageBooking.transport_booking_id != None
        ).count()
        print(f"  - Bookings with transport_booking_id: {bookings_with_transport}/{booking_count}")
        
        # Check booking → snapshot relationships
        print(f"\n📍 Booking → Snapshot Relationships:")
        bookings_with_snapshot = db.query(models.MarketInventorySnapshot).filter(
            models.MarketInventorySnapshot.booking_id != None
        ).count()
        print(f"  - Bookings with snapshots: {bookings_with_snapshot}")
        
        # Check published snapshots
        published_snapshots = db.query(models.MarketInventorySnapshot).filter(
            models.MarketInventorySnapshot.status == "published"
        ).count()
        ready_snapshots = db.query(models.MarketInventorySnapshot).filter(
            models.MarketInventorySnapshot.status == "ready_to_publish"
        ).count()
        print(f"  - Published snapshots: {published_snapshots}")
        print(f"  - Ready to publish snapshots: {ready_snapshots}")
        
    finally:
        db.close()

def check_sample_bookings():
    """Show sample bookings with their related data"""
    print_section("3. SAMPLE BOOKINGS & RELATIONSHIPS")
    
    db = SessionLocal()
    
    try:
        bookings = db.query(models.StorageBooking).limit(5).all()
        
        if not bookings:
            print("❌ No bookings found in database")
            return
        
        for booking in bookings:
            print(f"\n📦 Booking: {str(booking.id)[:8]}...")
            print(f"   Crop: {booking.crop_type} | Qty: {booking.quantity_kg}kg")
            print(f"   Status: {booking.booking_status} | Vendor Confirmed: {booking.vendor_confirmed}")
            print(f"   Farmer: {str(booking.farmer_id)[:8] if booking.farmer_id else 'N/A'}")
            print(f"   Vendor: {str(booking.vendor_id)[:8] if booking.vendor_id else 'N/A'}")
            
            # Check transport
            if booking.transport_booking_id:
                transport = db.query(models.TransportBooking).filter(
                    models.TransportBooking.id == booking.transport_booking_id
                ).first()
                if transport:
                    print(f"   ✅ Transport: {str(transport.id)[:8]}... | Status: {transport.booking_status}")
                    print(f"      Created: {transport.created_at} | Updated: {transport.updated_at}")
                else:
                    print(f"   ⚠️  Transport ID linked but not found: {booking.transport_booking_id}")
            else:
                print(f"   ❌ No transport linked")
            
            # Check inspection
            if booking.ai_inspection_id:
                inspection = db.query(models.CropInspection).filter(
                    models.CropInspection.id == booking.ai_inspection_id
                ).first()
                if inspection:
                    print(f"   ✅ Inspection: Score={inspection.freshness_score} | Grade={inspection.grade}")
                else:
                    print(f"   ⚠️  Inspection ID linked but not found")
            else:
                print(f"   ❌ No inspection linked")
            
            # Check snapshot
            snapshot = db.query(models.MarketInventorySnapshot).filter(
                models.MarketInventorySnapshot.booking_id == booking.id
            ).first()
            if snapshot:
                print(f"   ✅ Snapshot: {str(snapshot.id)[:8]}... | Status: {snapshot.status}")
                print(f"      Certified: {snapshot.is_certified} | Cert Types: {snapshot.certification_types}")
                if snapshot.market_listing_id:
                    print(f"      Market Listing: {snapshot.market_listing_id}")
                else:
                    print(f"      Market Listing: Not published yet")
            else:
                print(f"   ❌ No snapshot created")
    
    finally:
        db.close()

def check_transport_details():
    """Detailed transport check"""
    print_section("4. TRANSPORT BOOKING DETAILS")
    
    db = SessionLocal()
    
    try:
        transports = db.query(models.TransportBooking).limit(5).all()
        
        if not transports:
            print("❌ No transports found in database")
            return
        
        for transport in transports:
            print(f"\n🚚 Transport: {str(transport.id)[:8]}...")
            print(f"   Status: {transport.booking_status}")
            print(f"   Payment Status: {transport.payment_status}")
            print(f"   Pickup: {transport.pickup_location} ({transport.pickup_date})")
            print(f"   Delivery: {transport.delivery_location}")
            print(f"   Cargo: {transport.crop_type} | Qty: {transport.quantity_kg}kg")
            print(f"   Created: {transport.created_at}")
            print(f"   Updated: {transport.updated_at}")
            
            # Check linked booking
            booking = db.query(models.StorageBooking).filter(
                models.StorageBooking.transport_booking_id == transport.id
            ).first()
            if booking:
                print(f"   ✅ Linked to Booking: {str(booking.id)[:8]}...")
            else:
                print(f"   ⚠️  Not linked to any booking")
    
    finally:
        db.close()

def check_snapshots():
    """Check snapshot details and data completeness"""
    print_section("5. MARKET INVENTORY SNAPSHOTS")
    
    db = SessionLocal()
    
    try:
        snapshots = db.query(models.MarketInventorySnapshot).limit(5).all()
        
        if not snapshots:
            print("❌ No snapshots found in database")
            return
        
        for snapshot in snapshots:
            print(f"\n📦 Snapshot: {str(snapshot.id)[:8]}...")
            print(f"   Booking: {str(snapshot.booking_id)[:8]}...")
            print(f"   Status: {snapshot.status}")
            print(f"   Crop: {snapshot.crop_type} | Qty: {snapshot.quantity_kg}kg | Grade: {snapshot.grade}")
            print(f"   Quality Score: {snapshot.quality_score} | Freshness: {snapshot.freshness}")
            print(f"   Certified: {snapshot.is_certified} | Types: {snapshot.certification_types}")
            print(f"   Has Pest Alerts: {snapshot.has_pest_alerts} | Pest Count: {snapshot.pest_count}")
            print(f"   Sensors Collected: {len(snapshot.sensors) if snapshot.sensors else 0}")
            print(f"   Pest Events: {len(snapshot.pest_events) if snapshot.pest_events else 0}")
            print(f"   Certificates: {len(snapshot.certificates) if snapshot.certificates else 0}")
            
            if snapshot.market_listing_id:
                print(f"   ✅ Published to Market Connect: {snapshot.market_listing_id}")
                print(f"      Published At: {snapshot.published_at}")
            else:
                print(f"   ❌ Not published to Market Connect yet")
            
            print(f"   Created: {snapshot.created_at}")
            print(f"   Updated: {snapshot.updated_at}")
    
    finally:
        db.close()

def check_mongodb():
    """Check MongoDB market listings"""
    print_section("6. MONGODB MARKET LISTINGS")
    
    try:
        from app.connections.mongo_connection import get_mongo_db
        
        mongo_db = get_mongo_db()
        col = mongo_db.get_collection("market_listings")
        
        count = col.count_documents({})
        print(f"✅ Total Market Listings: {count}")
        
        if count > 0:
            # Show sample listings
            listings = list(col.find().limit(3))
            for listing in listings:
                booking_id = listing.get('booking_id', 'N/A')
                crop = listing.get('crop_type', 'N/A')
                qty = listing.get('quantity_kg', 0)
                cert = listing.get('is_certified', False)
                print(f"   - {booking_id[:8]}... | {crop} | {qty}kg | Certified: {cert}")
    
    except Exception as e:
        print(f"❌ MongoDB Error: {str(e)}")

def check_iot_pest_certs():
    """Check IoT, pest, and certificate data"""
    print_section("7. IOT, PEST & CERTIFICATE DATA")
    
    db = SessionLocal()
    
    try:
        # IoT Sensors
        sensors = db.query(models.IoTSensor).limit(3).all()
        print(f"\n🌡️  IoT Sensors ({db.query(models.IoTSensor).count()} total):")
        if sensors:
            for sensor in sensors:
                latest = db.query(models.SensorReading).filter(
                    models.SensorReading.sensor_id == sensor.id
                ).order_by(models.SensorReading.reading_time.desc()).first()
                reading = f"{latest.reading_value}{latest.reading_unit}" if latest else "N/A"
                print(f"   - {sensor.sensor_type}: {reading} (Location: {str(sensor.location_id)[:8]}...)")
        else:
            print("   ❌ No sensors found")
        
        # Pest Detections
        pests = db.query(models.PestDetection).limit(3).all()
        print(f"\n🐛 Pest Detections ({db.query(models.PestDetection).count()} total):")
        if pests:
            for pest in pests:
                print(f"   - {pest.pest_type}: {pest.severity_level} (Confidence: {pest.confidence_score}%)")
                print(f"     Location: {str(pest.location_id)[:8]}... | Detected: {pest.detected_at}")
        else:
            print("   ❌ No pests detected")
        
        # Certificates
        certs = db.query(models.ComplianceCertificate).limit(3).all()
        print(f"\n📜 Compliance Certificates ({db.query(models.ComplianceCertificate).count()} total):")
        if certs:
            for cert in certs:
                print(f"   - {cert.certificate_type}: {cert.status}")
                print(f"     Vendor: {str(cert.vendor_id)[:8]}... | Expires: {cert.expiry_date}")
        else:
            print("   ❌ No certificates found")
        
        # Storage Certificates
        storage_certs = db.query(models.StorageCertificate).limit(3).all()
        print(f"\n🎖️  Storage Certificates ({db.query(models.StorageCertificate).count()} total):")
        if storage_certs:
            for cert in storage_certs:
                print(f"   - {cert.certificate_number}: {cert.certificate_status}")
                print(f"     Booking: {str(cert.booking_id)[:8]}... | Issued: {cert.issued_date}")
        else:
            print("   ❌ No storage certificates issued")
    
    finally:
        db.close()

def main():
    print("\n" + "="*80)
    print("  🔍 SGUARD COMPLETE SYSTEM CHECK - December 17, 2025")
    print("="*80)
    
    check_tables()
    check_relationships()
    check_sample_bookings()
    check_transport_details()
    check_snapshots()
    check_iot_pest_certs()
    check_mongodb()
    
    print_section("SUMMARY & NEXT STEPS")
    print("""
✅ If all sections show data:
   1. System is correctly storing data across all tables
   2. Relationships (booking→transport→snapshot→market) are intact
   3. Ready for production submission

⚠️ If sections are missing:
   1. Run a test flow: create booking → vendor confirm → transport created → snapshot → publish
   2. Check Backend/test_complete_flow.py for end-to-end testing
   3. Monitor logs for errors during each step

📋 What should be working:
   - Farmer creates booking → transport_booking_id set
   - Vendor confirms → TransportBooking created with CONFIRMED status
   - MarketInventorySnapshot created with all IoT/pest/cert data
   - Publish to MongoDB market_listings collection
   - /my-bookings returns transport with status, updated_at
   - /vendor-bookings returns transport details
   - /snapshots/{booking_id}/publish creates listing in MongoDB

    """)

if __name__ == "__main__":
    main()
