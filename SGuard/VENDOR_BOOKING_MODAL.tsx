/**
 * Vendor Booking Details Modal - Shows booking + transport assignment & status control
 * Add this to src/app/vendor/VendorStorageGuard.tsx
 */

// Add to state declarations:
const [selectedBookingForDetails, setSelectedBookingForDetails] = useState<any>(null);
const [showBookingDetailsModal, setShowBookingDetailsModal] = useState(false);
const [updatingTransportStatus, setUpdatingTransportStatus] = useState(false);
const [transportStatusMessage, setTransportStatusMessage] = useState('');

// Add this component before the return statement:

const VendorBookingDetailsModal = ({ booking, isOpen, onClose }: any) => {
  const [newStatus, setNewStatus] = useState('');
  const [updating, setUpdating] = useState(false);

  if (!isOpen || !booking) return null;

  const transport = booking.transport;
  const startDate = booking.start_date ? new Date(booking.start_date) : null;
  const endDate = booking.end_date ? new Date(booking.end_date) : null;
  const daysBooked = booking.duration_days || 0;

  // Transport status timeline
  const transportStatuses = [
    { status: 'PENDING', label: 'Awaiting Assignment', icon: '⏳', color: 'bg-gray-100' },
    { status: 'CONFIRMED', label: 'Vehicle Assigned', icon: '✅', color: 'bg-blue-100' },
    { status: 'IN_TRANSIT', label: 'In Transit', icon: '🚚', color: 'bg-yellow-100' },
    { status: 'DELIVERED', label: 'Delivered', icon: '✔️', color: 'bg-green-100' },
  ];

  const currentStatusIndex = transportStatuses.findIndex(s => s.status === (transport?.status || 'PENDING'));

  const handleStatusUpdate = async () => {
    if (!newStatus || !transport) {
      alert('Please select a new status');
      return;
    }

    setUpdating(true);
    try {
      const response = await fetch(`/api/storage-guard/transport/${transport.id}/status`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          vendor_id: vendor?.id,
          status: newStatus,
        }),
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Failed to update transport status');
      }

      const updated = await response.json();
      
      // Update the booking state with new transport
      const updatedBooking = { ...booking, transport: updated };
      setSelectedBookingForDetails(updatedBooking);
      setNewStatus('');
      setTransportStatusMessage(`✅ Status updated to ${newStatus}`);
      setTimeout(() => setTransportStatusMessage(''), 3000);

      // Refresh vendor bookings list
      setTimeout(() => {
        fetchVendorBookings();
      }, 500);
    } catch (error) {
      console.error('❌ Status update error:', error);
      setTransportStatusMessage(`❌ Error: ${error.message}`);
    } finally {
      setUpdating(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg max-w-4xl w-full max-h-[90vh] overflow-y-auto p-6">
        {/* Header */}
        <div className="flex justify-between items-start mb-6">
          <div>
            <h2 className="text-2xl font-bold">{booking.crop_type} Storage Booking</h2>
            <p className="text-sm text-gray-500 mt-1">Farmer: {booking.farmer_name || 'N/A'}</p>
          </div>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600 text-2xl"
          >
            ✕
          </button>
        </div>

        {/* Booking Status */}
        <div className="mb-6">
          <h3 className="font-semibold mb-3">📋 Booking Status</h3>
          <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
            <div>
              <p className="text-xs text-gray-600">Status</p>
              <span className={`inline-block px-3 py-1 rounded-full text-sm font-medium ${
                booking.booking_status === 'COMPLETED' ? 'bg-green-100 text-green-800' :
                booking.booking_status === 'ACTIVE' ? 'bg-blue-100 text-blue-800' :
                booking.booking_status === 'PENDING' ? 'bg-yellow-100 text-yellow-800' :
                'bg-gray-100 text-gray-800'
              }`}>
                {booking.booking_status}
              </span>
            </div>
            <div>
              <p className="text-xs text-gray-600">Quantity</p>
              <p className="font-semibold">{booking.quantity_kg} kg</p>
            </div>
            <div>
              <p className="text-xs text-gray-600">Duration</p>
              <p className="font-semibold">{daysBooked} days</p>
            </div>
            <div>
              <p className="text-xs text-gray-600">Total Price</p>
              <p className="font-semibold text-green-600">₹{booking.total_price?.toLocaleString()}</p>
            </div>
            <div>
              <p className="text-xs text-gray-600">Your Commission</p>
              <p className="font-semibold text-blue-600">₹{booking.commission_amount?.toLocaleString() || '0'}</p>
            </div>
          </div>
        </div>

        {/* Storage Period */}
        <div className="mb-6 p-4 bg-gray-50 rounded-lg">
          <h3 className="font-semibold mb-3">📅 Storage Period</h3>
          <div className="grid grid-cols-3 gap-4">
            <div>
              <p className="text-xs text-gray-600">Start Date</p>
              <p className="font-medium">{startDate?.toLocaleDateString('en-IN')}</p>
            </div>
            <div>
              <p className="text-xs text-gray-600">End Date</p>
              <p className="font-medium">{endDate?.toLocaleDateString('en-IN')}</p>
            </div>
            <div>
              <p className="text-xs text-gray-600">Days Remaining</p>
              <p className="font-medium text-blue-600">
                {Math.max(0, Math.ceil((endDate?.getTime() || 0 - Date.now()) / (1000 * 60 * 60 * 24)))} days
              </p>
            </div>
          </div>
        </div>

        {/* Farmer Info */}
        <div className="mb-6 p-4 bg-blue-50 border border-blue-200 rounded-lg">
          <h3 className="font-semibold mb-3">👤 Farmer Information</h3>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-xs text-gray-600">Name</p>
              <p className="font-medium">{booking.farmer_name || 'N/A'}</p>
            </div>
            <div>
              <p className="text-xs text-gray-600">Phone</p>
              <p className="font-medium">{booking.farmer_phone || 'N/A'}</p>
            </div>
            <div className="col-span-2">
              <p className="text-xs text-gray-600">Address</p>
              <p className="font-medium">{booking.farmer_address || 'N/A'}</p>
            </div>
          </div>
        </div>

        {/* Transport Tracking Section */}
        <div className="mb-6">
          <h3 className="font-semibold mb-4">🚚 Transport Management</h3>

          {!transport ? (
            <div className="p-4 bg-red-50 border border-red-200 rounded-lg">
              <p className="text-red-800"><strong>⚠️ No transport assigned yet</strong></p>
              <p className="text-sm text-red-700 mt-1">
                To confirm this booking, you must:
              </p>
              <ol className="list-decimal list-inside text-sm text-red-700 mt-2 space-y-1">
                <li>Have selected a vehicle from the dropdown</li>
                <li>Clicked "Confirm & Assign Transport"</li>
              </ol>
            </div>
          ) : (
            <>
              {/* Status Timeline */}
              <div className="mb-6 p-4 bg-gray-50 rounded-lg">
                <p className="text-sm font-medium mb-3">Transport Status Progress</p>
                <div className="flex justify-between items-center">
                  {transportStatuses.map((s, idx) => (
                    <div key={s.status} className="flex flex-col items-center flex-1">
                      <div className={`w-10 h-10 rounded-full flex items-center justify-center ${
                        idx <= currentStatusIndex ? s.color : 'bg-gray-100'
                      } mb-2`}>
                        {s.icon}
                      </div>
                      <p className={`text-xs text-center font-medium ${
                        idx <= currentStatusIndex ? 'text-gray-900' : 'text-gray-500'
                      }`}>
                        {s.label}
                      </p>
                      {idx < transportStatuses.length - 1 && (
                        <div className={`h-1 w-full mx-1 mt-2 ${
                          idx < currentStatusIndex ? 'bg-green-400' : 'bg-gray-200'
                        }`} />
                      )}
                    </div>
                  ))}
                </div>
              </div>

              {/* Transport Details */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
                <div className="p-4 border rounded-lg">
                  <p className="text-xs text-gray-600 mb-1">📍 Pickup Location</p>
                  <p className="font-medium text-sm">{transport.pickup_location}</p>
                  <p className="text-xs text-gray-500 mt-2">
                    📅 {new Date(transport.pickup_date).toLocaleString('en-IN')}
                  </p>
                </div>
                <div className="p-4 border rounded-lg">
                  <p className="text-xs text-gray-600 mb-1">🏪 Delivery Location</p>
                  <p className="font-medium text-sm">{transport.delivery_location}</p>
                  <p className="text-xs text-gray-500 mt-2">Storage facility address</p>
                </div>
              </div>

              {/* Cargo Info */}
              <div className="grid grid-cols-2 gap-4 mb-4 p-4 bg-blue-50 rounded-lg">
                <div>
                  <p className="text-xs text-gray-600">Cargo Type</p>
                  <p className="font-medium">{transport.cargo_type}</p>
                </div>
                <div>
                  <p className="text-xs text-gray-600">Quantity</p>
                  <p className="font-medium">{transport.quantity_kg} kg</p>
                </div>
              </div>

              {/* Current Status Display */}
              <div className={`p-4 rounded-lg mb-4 ${
                transport.status === 'DELIVERED' ? 'bg-green-50 border border-green-200' :
                transport.status === 'IN_TRANSIT' ? 'bg-yellow-50 border border-yellow-200' :
                transport.status === 'CONFIRMED' ? 'bg-blue-50 border border-blue-200' :
                'bg-gray-50 border border-gray-200'
              }`}>
                <p className="font-semibold mb-2">Current Status: {transport.status}</p>
                <p className={`text-sm ${
                  transport.status === 'DELIVERED' ? 'text-green-800' :
                  transport.status === 'IN_TRANSIT' ? 'text-yellow-800' :
                  transport.status === 'CONFIRMED' ? 'text-blue-800' :
                  'text-gray-800'
                }`}>
                  {transport.status === 'CONFIRMED' && '✅ Vehicle confirmed. Driver will contact farmer for pickup.'}
                  {transport.status === 'IN_TRANSIT' && '🚚 Transport is on the way to storage facility.'}
                  {transport.status === 'DELIVERED' && '✔️ Successfully delivered to storage facility.'}
                </p>
              </div>

              {/* Status Update Controls */}
              {transport.status !== 'DELIVERED' && (
                <div className="p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
                  <p className="font-semibold mb-3">📊 Update Transport Status</p>
                  <div className="flex gap-2 mb-3">
                    <select
                      value={newStatus}
                      onChange={(e) => setNewStatus(e.target.value)}
                      className="flex-1 px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                      disabled={updating}
                    >
                      <option value="">Select new status...</option>
                      {transport.status === 'CONFIRMED' && (
                        <option value="IN_TRANSIT">🚚 Mark as In Transit</option>
                      )}
                      {transport.status === 'IN_TRANSIT' && (
                        <option value="DELIVERED">✔️ Mark as Delivered</option>
                      )}
                    </select>
                    <button
                      onClick={handleStatusUpdate}
                      disabled={!newStatus || updating}
                      className={`px-4 py-2 rounded-lg text-white font-medium ${
                        !newStatus || updating
                          ? 'bg-gray-400 cursor-not-allowed'
                          : 'bg-green-600 hover:bg-green-700'
                      }`}
                    >
                      {updating ? 'Updating...' : 'Update'}
                    </button>
                  </div>
                  {transportStatusMessage && (
                    <p className={`text-sm ${
                      transportStatusMessage.startsWith('✅') ? 'text-green-700' : 'text-red-700'
                    }`}>
                      {transportStatusMessage}
                    </p>
                  )}
                </div>
              )}

              {/* Last Updated */}
              <p className="text-xs text-gray-500 mt-4 text-center">
                Last updated: {new Date(transport.updated_at || booking.updated_at).toLocaleString('en-IN')}
              </p>
            </>
          )}
        </div>

        {/* Location Info */}
        <div className="mb-6">
          <h3 className="font-semibold mb-3">🏢 Storage Facility</h3>
          <div className="p-4 border rounded-lg">
            <p className="font-medium">{booking.location_name}</p>
            <p className="text-sm text-gray-600">{booking.location_address}</p>
          </div>
        </div>

        {/* Close Button */}
        <button
          onClick={onClose}
          className="w-full mt-6 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-medium"
        >
          Close
        </button>
      </div>
    </div>
  );
};

// Update vendor booking cards to add click handlers and render modal:
// Replace the existing booking card rendering with this:

{pendingBookings.map((booking) => (
  <div
    key={booking.id}
    onClick={() => {
      setSelectedBookingForDetails(booking);
      setShowBookingDetailsModal(true);
    }}
    className="p-4 border rounded-lg hover:shadow-md transition-all cursor-pointer"
  >
    {/* ... existing booking card content ... */}
  </div>
))}

// And render the modal in the return statement:
<VendorBookingDetailsModal
  booking={selectedBookingForDetails}
  isOpen={showBookingDetailsModal}
  onClose={() => {
    setShowBookingDetailsModal(false);
    setSelectedBookingForDetails(null);
  }}
/>
