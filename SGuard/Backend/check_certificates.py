from app.connections.postgres_connection import get_db
from app.schemas import postgres_base as models

db = next(get_db())
certs = db.query(models.StorageCertificate).all()

print(f"Total certificates: {len(certs)}")
for i, c in enumerate(certs):
    print(f"\nCertificate {i+1}:")
    print(f"  ID: {c.id}")
    print(f"  Number: {c.certificate_number}")
    print(f"  Status: {c.certificate_status}")
    print(f"  Issued Date: {c.issued_date}")
    print(f"  Quality Score: {c.overall_quality_score}")
    print(f"  Booking ID: {c.booking_id}")
    print(f"  Crop Type: {c.crop_type}")
    print(f"  Initial Grade: {c.initial_grade}")
    print(f"  Final Grade: {c.final_grade}")
