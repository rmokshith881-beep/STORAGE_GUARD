"""
Check if rejected users show up in admin dashboard
"""
import requests
import json

BASE_URL = "http://localhost:8000"

# Login as admin
print("🔐 Logging in as admin...")
login_response = requests.post(
    f"{BASE_URL}/login",
    json={"email": "nbnaik@kisaanparivar.com", "password": "Nbnaik@1234"}
)
token = login_response.json()["access_token"]
print(f"✅ Logged in\n")

headers = {"Authorization": f"Bearer {token}"}

# Get all farmers
print("📋 Getting all farmers...")
response = requests.get(f"{BASE_URL}/admin/farmers", headers=headers)
farmers = response.json()

print(f"Total farmers: {len(farmers)}\n")

# Check verification statuses
pending = [f for f in farmers if f.get('verification_status') == 'pending']
approved = [f for f in farmers if f.get('verification_status') == 'approved']
rejected = [f for f in farmers if f.get('verification_status') == 'rejected']

print(f"📊 Farmer Status Breakdown:")
print(f"   Pending:  {len(pending)}")
print(f"   Approved: {len(approved)}")
print(f"   Rejected: {len(rejected)}")

print(f"\n📝 Rejected Farmers:")
if rejected:
    for farmer in rejected:
        print(f"   • {farmer.get('full_name')} ({farmer.get('email')})")
        print(f"     Status: {farmer.get('verification_status')}")
        print(f"     ID: {farmer.get('id')}")
else:
    print("   (None)")

# Check buyers too
print("\n" + "="*60)
print("📋 Getting all buyers...")
response = requests.get(f"{BASE_URL}/admin/buyers", headers=headers)
buyers = response.json()

print(f"Total buyers: {len(buyers)}\n")

pending = [b for b in buyers if b.get('verification_status') == 'pending']
approved = [b for b in buyers if b.get('verification_status') == 'approved']
rejected = [b for b in buyers if b.get('verification_status') == 'rejected']

print(f"📊 Buyer Status Breakdown:")
print(f"   Pending:  {len(pending)}")
print(f"   Approved: {len(approved)}")
print(f"   Rejected: {len(rejected)}")

print(f"\n📝 Rejected Buyers:")
if rejected:
    for buyer in rejected:
        print(f"   • {buyer.get('full_name')} ({buyer.get('email')})")
        print(f"     Status: {buyer.get('verification_status')}")
        print(f"     ID: {buyer.get('id')}")
else:
    print("   (None)")

# Check vendors
print("\n" + "="*60)
print("📋 Getting all vendors...")
response = requests.get(f"{BASE_URL}/admin/vendors", headers=headers)
vendors = response.json()

print(f"Total vendors: {len(vendors)}\n")

pending = [v for v in vendors if v.get('verification_status') == 'pending']
approved = [v for v in vendors if v.get('verification_status') == 'approved']
rejected = [v for v in vendors if v.get('verification_status') == 'rejected']

print(f"📊 Vendor Status Breakdown:")
print(f"   Pending:  {len(pending)}")
print(f"   Approved: {len(approved)}")
print(f"   Rejected: {len(rejected)}")

print(f"\n📝 Rejected Vendors:")
if rejected:
    for vendor in rejected:
        print(f"   • {vendor.get('full_name')} ({vendor.get('email')})")
        print(f"     Status: {vendor.get('verification_status')}")
        print(f"     ID: {vendor.get('id')}")
else:
    print("   (None)")

# Check landowners
print("\n" + "="*60)
print("📋 Getting all landowners...")
response = requests.get(f"{BASE_URL}/admin/landowners", headers=headers)
landowners = response.json()

print(f"Total landowners: {len(landowners)}\n")

pending = [l for l in landowners if l.get('verification_status') == 'pending']
approved = [l for l in landowners if l.get('verification_status') == 'approved']
rejected = [l for l in landowners if l.get('verification_status') == 'rejected']

print(f"📊 Landowner Status Breakdown:")
print(f"   Pending:  {len(pending)}")
print(f"   Approved: {len(approved)}")
print(f"   Rejected: {len(rejected)}")

print(f"\n📝 Rejected Landowners:")
if rejected:
    for landowner in rejected:
        print(f"   • {landowner.get('full_name')} ({landowner.get('email')})")
        print(f"     Status: {landowner.get('verification_status')}")
        print(f"     ID: {landowner.get('id')}")
else:
    print("   (None)")
