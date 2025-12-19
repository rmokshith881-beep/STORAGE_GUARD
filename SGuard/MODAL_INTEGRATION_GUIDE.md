# Transport Tracking Modal Integration Guide

## Overview
This guide shows exactly where to add the BookingDetailModal and VendorBookingDetailsModal components in your existing files.

---

## 1. FARMER: StorageGuard.tsx Integration

### File: `frontend/src/app/farmer/storageguard/StorageGuard.tsx`

#### Step 1: Add State Variables (at top of component, with other useState declarations)
```typescript
// Around line 60-80, add these new state variables:
const [selectedBookingForDetails, setSelectedBookingForDetails] = useState<any>(null);
const [showBookingDetailsModal, setShowBookingDetailsModal] = useState(false);
```

#### Step 2: Add Modal Component (before the return statement)
Paste the entire `BookingDetailsModal` component from FARMER_BOOKING_MODAL.tsx file.
This includes all the transport timeline, status display, and location info.

#### Step 3: Update My Bookings Card Click Handler
Find the section where you render myBookings (likely around line 500-600, in the "My Bookings" tab):

**BEFORE:**
```typescript
{myBookings.map((booking) => (
  <div key={booking.id} className="p-4 border rounded-lg">
    {/* booking content */}
  </div>
))}
```

**AFTER:**
```typescript
{myBookings.map((booking) => (
  <div
    key={booking.id}
    onClick={() => {
      setSelectedBookingForDetails(booking);
      setShowBookingDetailsModal(true);
    }}
    className="p-4 border rounded-lg hover:shadow-md transition-all cursor-pointer"
  >
    {/* booking content */}
  </div>
))}
```

#### Step 4: Render Modal in Return Statement
Find the return statement and add this near the end of the JSX (before the closing fragment):

```typescript
<BookingDetailsModal
  booking={selectedBookingForDetails}
  isOpen={showBookingDetailsModal}
  onClose={() => {
    setShowBookingDetailsModal(false);
    setSelectedBookingForDetails(null);
  }}
/>
```

---

## 2. VENDOR: VendorStorageGuard.tsx Integration

### File: `frontend/src/app/vendor/VendorStorageGuard.tsx`

#### Step 1: Add State Variables (at top of component)
```typescript
// Around line 60-80, add these new state variables:
const [selectedBookingForDetails, setSelectedBookingForDetails] = useState<any>(null);
const [showBookingDetailsModal, setShowBookingDetailsModal] = useState(false);
const [updatingTransportStatus, setUpdatingTransportStatus] = useState(false);
const [transportStatusMessage, setTransportStatusMessage] = useState('');
```

#### Step 2: Add Modal Component (before the return statement)
Paste the entire `VendorBookingDetailsModal` component from VENDOR_BOOKING_MODAL.tsx file.
This includes status timeline, farmer info, and vendor controls for status updates.

#### Step 3: Update Booking Cards Click Handlers
Find where you render pendingBookings, activeBookings, completedBookings:

**BEFORE:**
```typescript
{pendingBookings.map((booking) => (
  <div key={booking.id} className="p-4 border rounded-lg">
    {/* booking content */}
  </div>
))}
```

**AFTER:**
```typescript
{pendingBookings.map((booking) => (
  <div
    key={booking.id}
    onClick={() => {
      setSelectedBookingForDetails(booking);
      setShowBookingDetailsModal(true);
    }}
    className="p-4 border rounded-lg hover:shadow-md transition-all cursor-pointer"
  >
    {/* booking content */}
  </div>
))}
```

Do this for all three booking lists:
- pendingBookings
- activeBookings  
- completedBookings

#### Step 4: Render Modal in Return Statement
Find the return statement and add this near the end (before the closing fragment):

```typescript
<VendorBookingDetailsModal
  booking={selectedBookingForDetails}
  isOpen={showBookingDetailsModal}
  onClose={() => {
    setShowBookingDetailsModal(false);
    setSelectedBookingForDetails(null);
  }}
/>
```

---

## 3. Backend: Storage Guard Router Updates

### File: `Backend/app/routers/storage_guard.py`

The following endpoints should already be in place (added in previous steps):

#### Endpoint 1: Get Transport Details
```
GET /storage-guard/transport/{transport_id}
```
Returns complete transport object with vendor details.

#### Endpoint 2: Update Transport Status
```
POST /storage-guard/transport/{transport_id}/status
Body: {
  "vendor_id": "uuid",
  "status": "IN_TRANSIT" | "DELIVERED" | "CANCELLED"
}
```
Updates booking_status in TransportBooking table.

**Verify these are in storage_guard.py around lines 3900-4030**

---

## 4. Key Features Implementation Checklist

### Farmer Side (StorageGuard.tsx):
- [ ] Added state for selectedBookingForDetails and showBookingDetailsModal
- [ ] Added BookingDetailsModal component
- [ ] Added onClick handlers to booking cards
- [ ] Booking card now has cursor-pointer and hover:shadow-md
- [ ] Modal renders with proper isOpen check
- [ ] Modal shows:
  - ✅ Booking basics (crop, quantity, duration, price, status)
  - ✅ Storage dates with days remaining countdown
  - ✅ Transport tracking timeline (PENDING → CONFIRMED → IN_TRANSIT → DELIVERED)
  - ✅ Pickup/delivery locations and date
  - ✅ Current status message (view-only for farmer)
  - ✅ "Waiting for vendor" message if no transport assigned
  - ✅ Storage facility info

### Vendor Side (VendorStorageGuard.tsx):
- [ ] Added state for booking details, modal, updating status, message
- [ ] Added VendorBookingDetailsModal component
- [ ] Added onClick handlers to all booking cards (pending/active/completed)
- [ ] Booking cards have cursor-pointer and hover:shadow-md
- [ ] Modal renders with proper isOpen check
- [ ] Modal shows:
  - ✅ Booking status and farmer info
  - ✅ Storage period with days remaining
  - ✅ Farmer contact details (name, phone, address)
  - ✅ Transport timeline with all 4 stages
  - ✅ Pickup/delivery locations with dates
  - ✅ Cargo details (type, quantity)
  - ✅ Current status with context message
  - ✅ Status update controls (dropdown + Update button)
  - ✅ Only show update options for valid status transitions:
    - CONFIRMED → IN_TRANSIT
    - IN_TRANSIT → DELIVERED
  - ✅ Error/success messages for status updates
  - ✅ Auto-refresh bookings list after status update

---

## 5. Testing the Integration

### Test Scenario 1: Farmer View
1. Open farmer Storage Guard UI
2. Go to "My Bookings" tab
3. Click on any booking card
4. Verify modal opens showing:
   - Booking details (crop, quantity, duration)
   - Current storage dates
   - Transport status (if assigned) or "Waiting for vendor" message
   - Timeline showing current progress

### Test Scenario 2: Vendor Assignment & Update
1. Open vendor UI with pending bookings
2. Click on a PENDING booking card
3. Verify modal shows:
   - Farmer information
   - "No transport assigned yet" message
4. Close modal, select vehicle from dropdown, click "Confirm & Assign Transport"
5. Verify booking moves to ACTIVE tab with transport assigned
6. Click the booking again
7. Verify modal now shows:
   - Transport timeline (PENDING → CONFIRMED is highlighted)
   - Status update dropdown (option: "Mark as In Transit")
8. Select "Mark as In Transit" and click Update
9. Verify:
   - Success message appears
   - Timeline updates to show IN_TRANSIT highlighted
   - Dropdown now shows only "Mark as Delivered" option
10. Update again to DELIVERED
11. Verify booking moves to COMPLETED tab

### Test Scenario 3: End-to-End Flow
1. Farmer creates booking for Tomato (500 kg, 30 days)
2. Farmer opens their Storage Guard → My Bookings
3. Farmer clicks booking → Modal shows PENDING transport
4. Vendor accepts booking, assigns vehicle
5. Farmer refreshes/clicks booking again → Modal now shows CONFIRMED transport with vehicle info
6. Vendor marks as IN_TRANSIT
7. Farmer sees IN_TRANSIT status with message "Your produce is on the way"
8. Vendor marks as DELIVERED
9. Farmer sees DELIVERED status with checkmark "Successfully delivered to storage facility"
10. Booking moves to COMPLETED in both UIs

---

## 6. API Contract Reference

### GET /vendor-bookings
```json
Response:
{
  "bookings": [
    {
      "id": "uuid",
      "booking_status": "PENDING|CONFIRMED|ACTIVE|COMPLETED",
      "crop_type": "Tomato",
      "quantity_kg": 500,
      "duration_days": 30,
      "total_price": 5000,
      "commission_amount": 500,
      "farmer_name": "John Doe",
      "farmer_phone": "9876543210",
      "farmer_address": "Village, District",
      "location_name": "Storage Hub A",
      "location_address": "...",
      "start_date": "2025-01-01T00:00:00",
      "end_date": "2025-01-31T00:00:00",
      "transport": {
        "id": "uuid",
        "status": "PENDING|CONFIRMED|IN_TRANSIT|DELIVERED",
        "pickup_location": "Farmer's farm",
        "delivery_location": "Storage facility",
        "pickup_date": "2025-01-01T10:30:00",
        "cargo_type": "Tomato",
        "quantity_kg": 500,
        "updated_at": "2025-12-16T06:59:48"
      }
    }
  ]
}
```

### GET /my-bookings
```json
Response:
{
  "bookings": [
    {
      "id": "uuid",
      "booking_status": "PENDING|CONFIRMED|ACTIVE|COMPLETED",
      "crop_type": "Tomato",
      "quantity_kg": 500,
      "duration_days": 30,
      "total_price": 5000,
      "location_name": "Storage Hub A",
      "location_address": "...",
      "start_date": "2025-01-01T00:00:00",
      "end_date": "2025-01-31T00:00:00",
      "transport": {
        "id": "uuid",
        "status": "PENDING|CONFIRMED|IN_TRANSIT|DELIVERED",
        "pickup_location": "Your farm address",
        "delivery_location": "Storage facility",
        "pickup_date": "2025-01-01T10:30:00",
        "cargo_type": "Tomato",
        "quantity_kg": 500,
        "updated_at": "2025-12-16T06:59:48"
      }
    }
  ]
}
```

### POST /transport/{transport_id}/status
```json
Request: {
  "vendor_id": "uuid",
  "status": "IN_TRANSIT|DELIVERED|CANCELLED"
}

Response: {
  "id": "uuid",
  "status": "IN_TRANSIT|DELIVERED|CANCELLED",
  "pickup_location": "...",
  "delivery_location": "...",
  "updated_at": "2025-12-16T07:15:22"
}
```

---

## 7. Common Issues & Fixes

### Issue: Modal doesn't open
**Fix:** Verify onClick handler is calling setShowBookingDetailsModal(true)

### Issue: Transport info not showing
**Fix:** Verify booking object has `transport` property from API response enrichment

### Issue: Status dropdown not showing options
**Fix:** Check transport.status matches expected values (CONFIRMED, IN_TRANSIT)

### Issue: Status update fails
**Fix:** 
1. Check vendor_id is being passed correctly
2. Verify backend endpoint exists in storage_guard.py
3. Check API_BASE_URL is correct in frontend

### Issue: Modal text is cut off
**Fix:** Increase max-w-3xl or max-w-4xl in modal className

---

## 8. Next Steps After Integration

1. **Test in browser** - Click bookings and verify modals open
2. **Test API calls** - Monitor network tab for /vendor-bookings, /my-bookings, /transport endpoints
3. **Test status updates** - Vendor flow: confirm → in-transit → delivered
4. **Test real-time refresh** - Auto-fetch bookings after status update
5. **Add WebSocket** (optional) - For live updates without refresh
6. **Mobile responsiveness** - Test on mobile (grid-cols-1 md:grid-cols-2 already set)

