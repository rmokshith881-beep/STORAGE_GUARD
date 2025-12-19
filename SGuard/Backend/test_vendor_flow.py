"""
Test Vendor Module Integration with Storage Guard Flow
=======================================================
This script tests the complete farmer → vendor → certificate workflow:

1. Farmer creates a storage booking (PENDING status)
2. Vendor views pending bookings in Requests → Storage Requests tab
3. Vendor accepts booking (status changes to CONFIRMED)
4. Vendor completes booking (status changes to COMPLETED)
5. Scheduler automatically generates certificate (within 15 minutes)
6. Certificate appears in farmer's portal

Usage:
    python test_vendor_flow.py
"""

import asyncio
import httpx
import sys
from datetime import datetime, timedelta

BASE_URL = "http://localhost:8000/api"


class Color:
    """Terminal color codes for better output"""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'


def print_header(text: str):
    """Print a formatted header"""
    print(f"\n{Color.HEADER}{Color.BOLD}{'=' * 80}")
    print(f"{text.center(80)}")
    print(f"{'=' * 80}{Color.ENDC}\n")


def print_success(text: str):
    """Print success message"""
    print(f"{Color.OKGREEN}✓ {text}{Color.ENDC}")


def print_error(text: str):
    """Print error message"""
    print(f"{Color.FAIL}✗ {text}{Color.ENDC}")


def print_info(text: str):
    """Print info message"""
    print(f"{Color.OKCYAN}ℹ {text}{Color.ENDC}")


def print_warning(text: str):
    """Print warning message"""
    print(f"{Color.WARNING}⚠ {text}{Color.ENDC}")


async def test_vendor_flow():
    """Test complete vendor module integration"""
    
    print_header("VENDOR MODULE INTEGRATION TEST")
    print_info("Testing farmer → vendor → certificate workflow")
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        
        # Step 1: Get test data (farmer, vendor, location)
        print_header("Step 1: Setup Test Data")
        
        try:
            # Get first farmer
            response = await client.get(f"{BASE_URL}/users/")
            if response.status_code != 200:
                print_error("Failed to fetch users")
                return False
            
            users = response.json()
            farmers = [u for u in users if u.get('role') == 'farmer']
            
            if not farmers:
                print_error("No farmers found in database")
                return False
            
            farmer = farmers[0]
            print_success(f"Found farmer: {farmer['full_name']} (ID: {farmer['id']})")
            
            # Get first vendor
            response = await client.get(f"{BASE_URL}/vendor/")
            if response.status_code != 200:
                print_error("Failed to fetch vendors")
                return False
            
            vendors = response.json()
            if not vendors:
                print_error("No vendors found in database")
                return False
            
            vendor = vendors[0]
            print_success(f"Found vendor: {vendor['business_name']} (ID: {vendor['id']})")
            
            # Get first storage location
            response = await client.get(f"{BASE_URL}/storage-guard/locations")
            if response.status_code != 200:
                print_error("Failed to fetch storage locations")
                return False
            
            locations = response.json()
            if not locations:
                print_error("No storage locations found")
                return False
            
            location = locations[0]
            print_success(f"Found location: {location['name']} (ID: {location['id']})")
            
        except Exception as e:
            print_error(f"Setup failed: {str(e)}")
            return False
        
        # Step 2: Create storage booking as farmer
        print_header("Step 2: Farmer Creates Storage Booking")
        
        try:
            booking_data = {
                "user_id": farmer['id'],
                "location_id": location['id'],
                "crop_type": "Wheat",
                "quantity_kg": 1000,
                "expected_duration_days": 90,
                "price_per_kg_per_month": 2.5
            }
            
            print_info(f"Creating booking: {booking_data['quantity_kg']}kg of {booking_data['crop_type']}")
            
            response = await client.post(
                f"{BASE_URL}/storage-guard/bookings",
                json=booking_data
            )
            
            if response.status_code not in [200, 201]:
                print_error(f"Failed to create booking: {response.text}")
                return False
            
            booking = response.json()
            booking_id = booking['id']
            print_success(f"Booking created: ID={booking_id}, Status={booking['status']}")
            
            # Verify booking is PENDING
            if booking['status'] != 'PENDING':
                print_error(f"Expected PENDING status, got {booking['status']}")
                return False
            
        except Exception as e:
            print_error(f"Booking creation failed: {str(e)}")
            return False
        
        # Step 3: Vendor fetches pending bookings
        print_header("Step 3: Vendor Views Pending Bookings")
        
        try:
            response = await client.get(
                f"{BASE_URL}/storage-guard/vendor-bookings",
                params={"vendor_id": vendor['id']}
            )
            
            if response.status_code != 200:
                print_error(f"Failed to fetch vendor bookings: {response.text}")
                return False
            
            vendor_bookings = response.json()
            print_success(f"Fetched {len(vendor_bookings)} bookings for vendor")
            
            # Find our booking
            our_booking = next((b for b in vendor_bookings if b['id'] == booking_id), None)
            
            if not our_booking:
                print_error(f"Booking {booking_id} not found in vendor's bookings")
                return False
            
            print_success(f"Found booking in vendor panel: {our_booking['crop_type']} - {our_booking['status']}")
            
            # Count pending bookings
            pending_count = len([b for b in vendor_bookings if b['status'] == 'PENDING'])
            print_info(f"Total pending bookings: {pending_count}")
            
        except Exception as e:
            print_error(f"Vendor bookings fetch failed: {str(e)}")
            return False
        
        # Step 4: Vendor accepts booking
        print_header("Step 4: Vendor Accepts Booking")
        
        try:
            response = await client.post(
                f"{BASE_URL}/storage-guard/bookings/{booking_id}/vendor-confirm",
                params={
                    "vendor_id": vendor['id'],
                    "confirmed": True
                }
            )
            
            if response.status_code != 200:
                print_error(f"Failed to confirm booking: {response.text}")
                return False
            
            confirmed_booking = response.json()
            print_success(f"Booking confirmed: Status={confirmed_booking['status']}")
            
            # Verify status is CONFIRMED
            if confirmed_booking['status'] != 'CONFIRMED':
                print_error(f"Expected CONFIRMED status, got {confirmed_booking['status']}")
                return False
            
            print_success(f"Vendor ID assigned: {confirmed_booking.get('vendor_id')}")
            
        except Exception as e:
            print_error(f"Booking confirmation failed: {str(e)}")
            return False
        
        # Step 5: Simulate storage period and complete booking
        print_header("Step 5: Vendor Completes Booking")
        
        try:
            print_info("Simulating storage period completion...")
            
            response = await client.post(
                f"{BASE_URL}/storage-guard/bookings/{booking_id}/complete"
            )
            
            if response.status_code != 200:
                print_error(f"Failed to complete booking: {response.text}")
                return False
            
            completed_booking = response.json()
            print_success(f"Booking completed: Status={completed_booking['status']}")
            
            # Verify status is COMPLETED
            if completed_booking['status'] != 'COMPLETED':
                print_error(f"Expected COMPLETED status, got {completed_booking['status']}")
                return False
            
            print_success(f"Actual end date set: {completed_booking.get('actual_end_date')}")
            
        except Exception as e:
            print_error(f"Booking completion failed: {str(e)}")
            return False
        
        # Step 6: Wait for certificate generation (scheduler runs every 15 minutes)
        print_header("Step 6: Certificate Generation")
        
        print_warning("Certificate generation is handled by the scheduler (runs every 15 minutes)")
        print_info("To test certificate generation immediately, run: python Backend/check_bookings_status.py")
        
        # Check if certificate exists
        try:
            response = await client.get(
                f"{BASE_URL}/storage-guard/certificates?user_id={farmer['id']}"
            )
            
            if response.status_code == 200:
                certificates = response.json()
                booking_cert = next((c for c in certificates if c['booking_id'] == booking_id), None)
                
                if booking_cert:
                    print_success(f"Certificate already exists: {booking_cert['certificate_id']}")
                    print_success(f"Issued: {booking_cert['issue_date']}")
                    print_success(f"Valid until: {booking_cert['expiry_date']}")
                else:
                    print_info(f"Certificate not yet generated (expected within 15 minutes)")
                    print_info(f"Scheduler will generate certificate for booking {booking_id}")
            
        except Exception as e:
            print_warning(f"Could not check certificate status: {str(e)}")
        
        # Step 7: Verify complete workflow
        print_header("Step 7: Workflow Verification")
        
        try:
            # Fetch final booking state
            response = await client.get(f"{BASE_URL}/storage-guard/bookings/{booking_id}")
            
            if response.status_code != 200:
                print_error("Failed to fetch final booking state")
                return False
            
            final_booking = response.json()
            
            print_success("Workflow Summary:")
            print(f"  • Booking ID: {final_booking['id']}")
            print(f"  • Farmer: {farmer['full_name']}")
            print(f"  • Vendor: {vendor['business_name']}")
            print(f"  • Location: {location['name']}")
            print(f"  • Crop: {final_booking['crop_type']}")
            print(f"  • Quantity: {final_booking['quantity_kg']} kg")
            print(f"  • Status: {final_booking['status']}")
            print(f"  • Created: {final_booking['created_at']}")
            print(f"  • Confirmed: {final_booking.get('confirmed_at', 'N/A')}")
            print(f"  • Completed: {final_booking.get('actual_end_date', 'N/A')}")
            
            print_success("\n✓ Vendor module integration test PASSED")
            print_info("\nNext steps:")
            print("  1. Open vendor portal: http://localhost:3000/vendor")
            print("  2. Navigate to Requests → Storage Requests tab")
            print("  3. Verify pending count badge on sidebar")
            print("  4. Test Accept/Reject/Complete actions")
            print("  5. Test auto-refresh (30 seconds)")
            print("  6. Wait 15 minutes for certificate generation")
            
            return True
            
        except Exception as e:
            print_error(f"Final verification failed: {str(e)}")
            return False


if __name__ == "__main__":
    print_info("Starting vendor flow integration test...")
    print_info("Make sure backend is running on http://localhost:8000")
    
    success = asyncio.run(test_vendor_flow())
    
    if success:
        print_header("TEST COMPLETED SUCCESSFULLY")
        sys.exit(0)
    else:
        print_header("TEST FAILED")
        sys.exit(1)
