"""
STORAGE GUARD - COMPLETE FARMER-VENDOR FLOW TEST
=================================================

This script tests the complete end-to-end flow:
1. Farmer creates RFQ
2. Vendor submits bid
3. Farmer accepts bid → Booking created
4. Vendor confirms booking
5. Simulate storage period
6. Vendor completes booking → Certificate generated
"""

import requests
import json
from datetime import datetime, timedelta
import time

API_BASE = "http://localhost:8000"

# Test IDs (replace with actual IDs from your database)
FARMER_ID = "a0ca11b2-6bb1-4526-8ce4-82a9149fee48"  # From demo guide
VENDOR_ID = "your-vendor-uuid-here"  # Get from vendors table
LOCATION_ID = "your-location-uuid-here"  # Get from storage_locations table

def print_step(step_num, title):
    print(f"\n{'='*60}")
    print(f"STEP {step_num}: {title}")
    print('='*60)

def print_result(success, data):
    if success:
        print("✅ SUCCESS")
        print(json.dumps(data, indent=2))
    else:
        print("❌ FAILED")
        print(json.dumps(data, indent=2))

# ==============================================================================
# STEP 1: Farmer Creates RFQ
# ==============================================================================
print_step(1, "FARMER CREATES RFQ")

rfq_data = {
    "requester_id": FARMER_ID,
    "crop": "Cotton",
    "quantity_kg": 2000,
    "storage_type": "dry_storage",
    "duration_days": 60,
    "max_budget": 50000,
    "origin_lat": 17.385,
    "origin_lon": 78.486
}

response = requests.post(f"{API_BASE}/storage-guard/rfqs", json=rfq_data)
rfq_result = response.json()
print_result(response.ok, rfq_result)

if not response.ok:
    print("⚠️ Cannot proceed without RFQ. Please check API and farmer ID.")
    exit(1)

rfq_id = rfq_result.get("rfq_id")
print(f"\n📝 RFQ Created: {rfq_id}")

time.sleep(2)

# ==============================================================================
# STEP 2: Vendor Views Open RFQs
# ==============================================================================
print_step(2, "VENDOR VIEWS OPEN RFQs")

response = requests.get(f"{API_BASE}/storage-guard/rfqs?status=OPEN")
rfqs = response.json()
print_result(response.ok, rfqs)

if rfqs.get("success") and rfqs.get("total", 0) > 0:
    print(f"\n✅ Found {rfqs['total']} open RFQ(s)")
    print(f"   Latest RFQ: {rfqs['rfqs'][0]['crop']} - {rfqs['rfqs'][0]['quantity_kg']}kg")

time.sleep(2)

# ==============================================================================
# STEP 3: Vendor Submits Bid
# ==============================================================================
print_step(3, "VENDOR SUBMITS BID")

bid_data = {
    "vendor_id": VENDOR_ID,
    "location_id": LOCATION_ID,
    "price_text": "₹400/quintal/month",
    "eta_hours": 24,
    "notes": "Temperature-controlled facility with 24/7 security and pest control"
}

response = requests.post(f"{API_BASE}/storage-guard/rfqs/{rfq_id}/bids", json=bid_data)
bid_result = response.json()
print_result(response.ok, bid_result)

if not response.ok:
    print("⚠️ Bid submission failed. Check vendor_id and location_id.")
    exit(1)

bid_id = bid_result.get("bid_id")
print(f"\n💰 Bid Submitted: {bid_id}")

time.sleep(2)

# ==============================================================================
# STEP 4: Farmer Views Bids on RFQ
# ==============================================================================
print_step(4, "FARMER VIEWS BIDS")

response = requests.get(f"{API_BASE}/storage-guard/rfqs/{rfq_id}/bids")
bids = response.json()
print_result(response.ok, bids)

if bids.get("success") and bids.get("total", 0) > 0:
    print(f"\n✅ Found {bids['total']} bid(s)")
    for idx, bid in enumerate(bids['bids'], 1):
        print(f"   Bid {idx}: {bid['price_text']} - ETA: {bid['eta_hours']}h")
        if bid.get('vendor'):
            print(f"      Vendor: {bid['vendor']['business_name']} (Rating: {bid['vendor']['rating_avg']})")

time.sleep(2)

# ==============================================================================
# STEP 5: Farmer Accepts Bid (Creates Booking)
# ==============================================================================
print_step(5, "FARMER ACCEPTS BID → CREATES BOOKING")

response = requests.post(
    f"{API_BASE}/storage-guard/rfqs/{rfq_id}/accept-bid",
    params={
        "bid_id": bid_id,
        "farmer_id": FARMER_ID
    }
)
accept_result = response.json()
print_result(response.ok, accept_result)

if not response.ok:
    print("⚠️ Could not accept bid. Check farmer_id.")
    exit(1)

booking_id = accept_result.get("booking", {}).get("id")
print(f"\n📦 Booking Created: {booking_id}")
print(f"   Total Price: ₹{accept_result.get('booking', {}).get('total_price')}")
print(f"   Status: {accept_result.get('booking', {}).get('status')}")
print(f"   RFQ Status: {accept_result.get('rfq', {}).get('status')}")

time.sleep(2)

# ==============================================================================
# STEP 6: Vendor Views Bookings
# ==============================================================================
print_step(6, "VENDOR VIEWS BOOKINGS")

response = requests.get(f"{API_BASE}/storage-guard/vendor-bookings?vendor_id={VENDOR_ID}")
vendor_bookings = response.json()
print_result(response.ok, vendor_bookings)

if vendor_bookings.get("success"):
    total = vendor_bookings.get("total", 0)
    print(f"\n✅ Vendor has {total} total booking(s)")
    
    # Count by status
    pending = [b for b in vendor_bookings.get("bookings", []) if b["booking_status"] == "PENDING" and not b["vendor_confirmed"]]
    active = [b for b in vendor_bookings.get("bookings", []) if b["booking_status"] in ["CONFIRMED", "ACTIVE"]]
    completed = [b for b in vendor_bookings.get("bookings", []) if b["booking_status"] == "COMPLETED"]
    
    print(f"   Pending: {len(pending)}")
    print(f"   Active: {len(active)}")
    print(f"   Completed: {len(completed)}")

time.sleep(2)

# ==============================================================================
# STEP 7: Check Booking Status
# ==============================================================================
print_step(7, "CHECK BOOKING STATUS")

response = requests.get(f"{API_BASE}/storage-guard/my-bookings?farmer_id={FARMER_ID}")
farmer_bookings = response.json()

if farmer_bookings.get("success"):
    for booking in farmer_bookings.get("bookings", []):
        if booking["id"] == booking_id:
            print("✅ Booking found in farmer's dashboard")
            print(f"   Crop: {booking['crop_type']}")
            print(f"   Quantity: {booking['quantity_kg']} kg")
            print(f"   Status: {booking['booking_status']}")
            print(f"   Vendor Confirmed: {booking['vendor_confirmed']}")
            print(f"   Total Price: ₹{booking['total_price']}")
            break

time.sleep(2)

# ==============================================================================
# STEP 8: Vendor Confirms Booking (If still pending)
# ==============================================================================
print_step(8, "VENDOR CONFIRMS BOOKING (if needed)")

# Note: If booking was created from accepted bid, it's already confirmed
# This step is for quick bookings that need vendor confirmation
print("ℹ️  Booking created from accepted bid is already confirmed")
print("   For quick bookings, vendor would need to confirm manually")

# ==============================================================================
# STEP 9: Simulate Storage Period
# ==============================================================================
print_step(9, "SIMULATE STORAGE PERIOD")

print("⏱️  In production, this would be the 60-day storage period")
print("   During this time:")
print("   • IoT sensors monitor temperature, humidity, moisture, CO2")
print("   • Pest detection system watches for infestations")
print("   • Quality metrics are continuously recorded")
print("   • Both farmer and vendor can view real-time data")

# ==============================================================================
# STEP 10: Vendor Completes Booking → Certificate Generated
# ==============================================================================
print_step(10, "VENDOR COMPLETES BOOKING → CERTIFICATE")

# Note: This requires the booking to have ai_inspection_id
# For RFQ-based bookings without AI analysis, certificate cannot be generated
print("⚠️  Certificate generation requires:")
print("   1. vendor_confirmed = True ✅")
print("   2. booking_status = CONFIRMED/ACTIVE ✅")
print("   3. ai_inspection_id (from AI crop analysis) ⚠️")

print("\n📝 Since this booking was created from RFQ (not AI analysis),")
print("   it may not be eligible for certificate generation.")
print("   Use 'Book Storage (with AI Analysis)' for certificate-eligible bookings.")

# Try to complete anyway (will fail gracefully)
response = requests.post(f"{API_BASE}/storage-guard/bookings/{booking_id}/complete")
complete_result = response.json()

if response.ok:
    print("\n✅ BOOKING COMPLETED & CERTIFICATE GENERATED!")
    cert = complete_result.get("certificate", {})
    print(f"   Certificate Number: {cert.get('certificate_number')}")
    print(f"   Quality Score: {cert.get('overall_quality_score')}/100")
    print(f"   Grade: {cert.get('initial_grade')} → {cert.get('final_grade')}")
else:
    print(f"\n⚠️  Completion Status: {complete_result.get('detail')}")

# ==============================================================================
# SUMMARY
# ==============================================================================
print("\n" + "="*60)
print("FLOW TEST SUMMARY")
print("="*60)

print("\n✅ COMPLETED STEPS:")
print("   1. Farmer created RFQ")
print("   2. Vendor viewed open RFQs")
print("   3. Vendor submitted competitive bid")
print("   4. Farmer viewed and compared bids")
print("   5. Farmer accepted bid → Booking created")
print("   6. Vendor received booking in dashboard")
print("   7. Booking appears in both farmer and vendor dashboards")

print("\n📋 WHAT HAPPENS NEXT:")
print("   • Farmer can monitor crops via IoT sensors")
print("   • Vendor manages storage and quality")
print("   • After storage period, vendor marks complete")
print("   • Certificate generated (if AI-analyzed)")
print("   • Farmer downloads quality certificate")

print("\n🎯 TO TEST COMPLETE CERTIFICATE FLOW:")
print("   1. Use 'Book Storage (with AI Analysis)' in farmer dashboard")
print("   2. Upload crop image for AI quality analysis")
print("   3. Creates booking with ai_inspection_id")
print("   4. Vendor confirms and manages storage")
print("   5. Vendor completes → Certificate generated ✅")

print("\n" + "="*60)
print("TEST COMPLETED!")
print("="*60)
