/**
 * Farmer Booking Details Modal - Shows booking info + transport tracking
 * Add this to src/app/farmer/storageguard/StorageGuard.tsx
 */

// Add to state declarations:
const [selectedBookingForDetails, setSelectedBookingForDetails] = useState<any>(null);
const [showBookingDetailsModal, setShowBookingDetailsModal] = useState(false);

// Add this component before the return statement (before the main JSX):

const BookingDetailsModal = ({ booking, isOpen, onClose }: any) => {
  if (!isOpen || !booking) return null;

  const transport = booking.transport;
  const startDate = booking.start_date ? new Date(booking.start_date) : null;
  const endDate = booking.end_date ? new Date(booking.end_date) : null;
  const daysRemaining = endDate ? Math.ceil((endDate.getTime() - Date.now()) / (1000 * 60 * 60 * 24)) : 0;

  // Transport status timeline
  const transportStatuses = [
    { status: 'PENDING', label: 'Awaiting Assignment', icon: '⏳', color: 'bg-gray-100' },
    { status: 'CONFIRMED', label: 'Vehicle Assigned', icon: '✅', color: 'bg-blue-100' },
    { status: 'IN_TRANSIT', label: 'In Transit', icon: '🚚', color: 'bg-yellow-100' },
    { status: 'DELIVERED', label: 'Delivered', icon: '✔️', color: 'bg-green-100' },
  ];

  const currentStatusIndex = transportStatuses.findIndex(s => s.status === (transport?.status || 'PENDING'));

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg max-w-3xl w-full max-h-[90vh] overflow-y-auto p-6">
        {/* Header */}
        <div className="flex justify-between items-start mb-6">
          <div>
            <h2 className="text-2xl font-bold">{booking.crop_type} Storage Booking</h2>
            <p className="text-sm text-gray-500 mt-1">Booking ID: {booking.id.substring(0, 8)}...</p>
          </div>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600 text-2xl"
          >
            ✕
          </button>
        </div>

        {/* Booking Details Grid */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6 p-4 bg-gray-50 rounded-lg">
          <div>
            <p className="text-xs text-gray-600 mb-1">Quantity</p>
            <p className="font-semibold text-lg">{booking.quantity_kg} kg</p>
          </div>
          <div>
            <p className="text-xs text-gray-600 mb-1">Duration</p>
            <p className="font-semibold text-lg">{booking.duration_days} days</p>
          </div>
          <div>
            <p className="text-xs text-gray-600 mb-1">Total Amount</p>
            <p className="font-semibold text-lg text-green-600">₹{booking.total_price?.toLocaleString()}</p>
          </div>
          <div>
            <p className="text-xs text-gray-600 mb-1">Status</p>
            <div className="flex gap-1">
              <span className={`px-2 py-1 rounded text-xs font-medium ${
                booking.booking_status === 'COMPLETED' ? 'bg-green-100 text-green-800' :
                booking.booking_status === 'ACTIVE' ? 'bg-blue-100 text-blue-800' :
                'bg-yellow-100 text-yellow-800'
              }`}>
                {booking.booking_status}
              </span>
            </div>
          </div>
        </div>

        {/* Dates Section */}
        <div className="mb-6">
          <h3 className="font-semibold mb-3">📅 Storage Period</h3>
          <div className="grid grid-cols-2 gap-4">
            <div className="p-3 border rounded-lg">
              <p className="text-xs text-gray-600">Start Date</p>
              <p className="font-medium">{startDate?.toLocaleDateString('en-IN')}</p>
            </div>
            <div className="p-3 border rounded-lg">
              <p className="text-xs text-gray-600">End Date</p>
              <p className="font-medium">{endDate?.toLocaleDateString('en-IN')}</p>
              {daysRemaining > 0 && <p className="text-xs text-blue-600 mt-1">{daysRemaining} days remaining</p>}
              {daysRemaining <= 0 && <p className="text-xs text-green-600 mt-1">✅ Completed</p>}
            </div>
          </div>
        </div>

        {/* Transport Tracking Section */}
        <div className="mb-6">
          <h3 className="font-semibold mb-4">🚚 Transport Tracking</h3>

          {!transport ? (
            <div className="p-4 bg-yellow-50 border border-yellow-200 rounded-lg text-center">
              <p className="text-yellow-800">⏳ <strong>Waiting for vendor to assign transport</strong></p>
              <p className="text-xs text-yellow-700 mt-1">Vendor will assign a vehicle and provide pickup details shortly.</p>
            </div>
          ) : (
            <>
              {/* Status Timeline */}
              <div className="mb-6">
                <div className="flex justify-between items-center mb-4">
                  {transportStatuses.map((s, idx) => (
                    <div key={s.status} className="flex flex-col items-center flex-1">
                      <div className={`w-10 h-10 rounded-full flex items-center justify-center ${
                        idx <= currentStatusIndex ? s.color : 'bg-gray-100'
                      } mb-2`}>
                        {s.icon}
                      </div>
                      <p className={`text-xs text-center ${idx <= currentStatusIndex ? 'text-gray-900 font-medium' : 'text-gray-500'}`}>
                        {s.label}
                      </p>
                      {idx < transportStatuses.length - 1 && (
                        <div className={`h-1 w-full mx-1 mt-2 ${idx < currentStatusIndex ? 'bg-green-400' : 'bg-gray-200'}`} />
                      )}
                    </div>
                  ))}
                </div>
              </div>

              {/* Transport Details */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
                <div className="p-4 border rounded-lg">
                  <p className="text-xs text-gray-600 mb-1">📍 Pickup Location</p>
                  <p className="font-medium">{transport.pickup_location}</p>
                  <p className="text-xs text-gray-500 mt-1">
                    📅 {new Date(transport.pickup_date).toLocaleString('en-IN')}
                  </p>
                </div>
                <div className="p-4 border rounded-lg">
                  <p className="text-xs text-gray-600 mb-1">🏪 Delivery Location</p>
                  <p className="font-medium">{transport.delivery_location}</p>
                  <p className="text-xs text-gray-500 mt-1">Storage facility</p>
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

              {/* Current Status */}
              <div className={`p-4 rounded-lg ${
                transport.status === 'DELIVERED' ? 'bg-green-50 border border-green-200' :
                transport.status === 'IN_TRANSIT' ? 'bg-yellow-50 border border-yellow-200' :
                'bg-blue-50 border border-blue-200'
              }`}>
                <p className="font-semibold mb-2">Current Status: {transport.status}</p>
                <p className={`text-sm ${
                  transport.status === 'DELIVERED' ? 'text-green-800' :
                  transport.status === 'IN_TRANSIT' ? 'text-yellow-800' :
                  'text-blue-800'
                }`}>
                  {transport.status === 'PENDING' && '⏳ Vendor is arranging pickup. You\'ll receive vehicle details shortly.'}
                  {transport.status === 'CONFIRMED' && '✅ Vehicle assigned and ready for pickup. Driver will contact you.'}
                  {transport.status === 'IN_TRANSIT' && '🚚 Your produce is on the way to the storage facility.'}
                  {transport.status === 'DELIVERED' && '✔️ Produce successfully delivered to storage facility.'}
                </p>
              </div>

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
          className="w-full mt-6 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
        >
          Close
        </button>
      </div>
    </div>
  );
};

// Update the My Bookings section to add click handlers:
// Replace the existing booking card rendering with this (find it in the my-bookings tab):

// In the map function where you render bookings, add onClick:
{myBookings.map((booking) => (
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
<BookingDetailsModal
  booking={selectedBookingForDetails}
  isOpen={showBookingDetailsModal}
  onClose={() => {
    setShowBookingDetailsModal(false);
    setSelectedBookingForDetails(null);
  }}
/>
