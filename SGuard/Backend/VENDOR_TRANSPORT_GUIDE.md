# 🚚 Vendor Transport Management Guide

## Overview
Vendors can now manage transport requests from farmers, assign vehicles, and track deliveries.

---

## Vendor Workflow

### 1. View Pending Transport Requests
**Endpoint:** `GET /storage-guard/transport/pending?vendor_id={vendor_id}`

**Response:**
```json
{
  "success": true,
  "count": 5,
  "transports": [
    {
      "id": "uuid",
      "farmer_id": "uuid",
      "pickup_location": "Farm, Hyderabad",
      "delivery_location": "Storage Facility",
      "crop_type": "Tomato",
      "quantity_kg": 1000,
      "pickup_date": "2025-12-13T09:00:00Z",
      "distance_km": 15,
      "total_price": 150,
      "created_at": "2025-12-13T08:00:00Z"
    }
  ]
}
```

---

### 2. Assign Vehicle to Transport
**Endpoint:** `PUT /storage-guard/transport/{transport_id}/assign-vehicle`

**Request Body:**
```json
{
  "vehicle_id": "uuid-of-transport-vehicle",
  "vendor_id": "uuid-of-vendor"
}
```

**What Happens:**
- ✅ Verifies vehicle exists and belongs to vendor
- ✅ Checks vehicle is available (not in_transit or maintenance)
- ✅ Links vehicle to transport booking
- ✅ Auto-confirms transport (PENDING → CONFIRMED)
- ✅ Updates vehicle status to "in_transit"
- ✅ Farmer can now see vehicle details

**Response:**
```json
{
  "message": "Vehicle assigned successfully",
  "transport_id": "uuid",
  "vehicle_id": "uuid",
  "vehicle_number": "AP09XX1234",
  "driver_name": "Ram Kumar",
  "driver_phone": "9876543210",
  "status": "CONFIRMED"
}
```

---

### 3. Update Transport Status
**Endpoint:** `PUT /storage-guard/transport/{transport_id}/status`

**Request Body:**
```json
{
  "booking_status": "in_transit"  // or: delivered, cancelled
}
```

**Status Pipeline:**
```
PENDING → CONFIRMED (auto when vehicle assigned)
  ↓
CONFIRMED → IN_TRANSIT (when driver picks up)
  ↓
IN_TRANSIT → DELIVERED (when arrived at destination)
```

---

### 4. Update Live Location
**Endpoint:** `PUT /storage-guard/transport/{transport_id}/location`

**Request Body:**
```json
{
  "lat": 17.4000,
  "lon": 78.5000
}
```

**Note:** If your `TransportBooking` table doesn't have `current_lat` and `current_lon` columns, this will be a no-op. You can track location via `TransportRoute` and `TransportTracking` tables instead.

---

## Farmer View After Assignment

When vendor assigns a vehicle, farmer sees:

**Click "View Vehicle & Driver Details" button:**
```
✅ Vehicle Assigned
Type: refrigerated_truck
Number: AP09XX1234
Driver: Ram Kumar
Contact: 9876543210
Capacity: 5000 kg

Route:
From: Farm, Hyderabad
To: Cold Storage Facility, Kondapur
Distance: 15 km
Cost: ₹150
```

---

## Setting Up Transport Vehicles

Vendors need to create vehicles in the `transport_vehicles` table:

### Example: Create Vehicle
```sql
INSERT INTO transport_vehicles (
  id, vendor_id, vehicle_type, vehicle_number,
  capacity_kg, driver_name, driver_phone, status
) VALUES (
  gen_random_uuid(),
  'vendor-uuid-here',
  'refrigerated_truck',
  'AP09XX1234',
  5000,
  'Ram Kumar',
  '9876543210',
  'available'
);
```

### Vehicle Types:
- `refrigerated_truck` — Cold storage transport
- `dry_cargo_truck` — Dry grains/pulses
- `temperature_controlled` — Premium cold chain
- `mini_truck` — Small loads
- `container_truck` — Large bulk

### Vehicle Status:
- `available` — Ready to be assigned
- `in_transit` — Currently on a trip
- `maintenance` — Under repair
- `out_of_service` — Not operational

---

## API Summary

| Method | Endpoint | Purpose |
|--------|----------|---------|
| `GET` | `/storage-guard/transport/pending` | View pending requests |
| `PUT` | `/storage-guard/transport/{id}/assign-vehicle` | Assign vehicle |
| `PUT` | `/storage-guard/transport/{id}/status` | Update status |
| `PUT` | `/storage-guard/transport/{id}/location` | Update live location |
| `GET` | `/storage-guard/transport/{id}/details` | Get full details (farmer & vendor) |

---

## Next Steps for Vendors

1. **Create Vehicles** in database (or via vendor UI)
2. **Monitor** `/transport/pending` endpoint
3. **Assign vehicles** via `/assign-vehicle` endpoint
4. **Update status** as delivery progresses
5. **Mark delivered** when complete

---

## Farmer Benefits

✅ See vehicle & driver details instantly
✅ Contact driver directly (call button)
✅ Track transport status in real-time
✅ Know when delivery is complete
✅ Generate certificate after delivery

---

## Technical Notes

- Vehicle assignment auto-confirms transport (PENDING → CONFIRMED)
- Delivery auto-records timestamp when status = DELIVERED
- Transport links to storage booking via `transport_booking_id`
- Farmers can view details anytime via "View Vehicle & Driver Details" button
- Vendor vehicles must have `status = 'available'` to be assignable

---

## Testing

```bash
# 1. Create transport request (as farmer)
POST /storage-guard/bookings/{booking_id}/transport

# 2. View pending (as vendor)
GET /storage-guard/transport/pending?vendor_id={vendor_id}

# 3. Assign vehicle (as vendor)
PUT /storage-guard/transport/{transport_id}/assign-vehicle
{
  "vehicle_id": "uuid",
  "vendor_id": "uuid"
}

# 4. Farmer views details
GET /storage-guard/transport/{transport_id}/details

# 5. Update to in-transit (as vendor)
PUT /storage-guard/transport/{transport_id}/status
{ "booking_status": "in_transit" }

# 6. Mark delivered (as vendor)
PUT /storage-guard/transport/{transport_id}/status
{ "booking_status": "delivered" }
```

---

## Status: ✅ Complete

All vendor transport management APIs are live and tested!
