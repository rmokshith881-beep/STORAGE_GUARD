from app.connections.postgres_connection import get_db
from app.schemas import postgres_base as models

db = next(get_db())

# Get all bookings
bookings = db.query(models.StorageBooking).all()
print(f"Total bookings: {len(bookings)}\n")

for b in bookings:
    print(f"Booking ID: {b.id}")
    print(f"  Crop: {b.crop_type}")
    print(f"  Status: {b.booking_status}")
    
    # Check if certificate exists for this booking
    cert = db.query(models.StorageCertificate).filter(
        models.StorageCertificate.booking_id == b.id
    ).first()
    
    if cert:
        print(f"  ✅ Certificate EXISTS:")
        print(f"     Certificate ID: {cert.id}")
        print(f"     Certificate Number: {cert.certificate_number}")
        print(f"     Status: {cert.certificate_status}")
    else:
        print(f"  ❌ No certificate found for this booking")
    
    print()
