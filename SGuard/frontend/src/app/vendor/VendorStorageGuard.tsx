'use client';

import { Card, CardContent, CardHeader, CardTitle } from "../farmer/ui/card";
import { Badge } from "../farmer/ui/badge";
import { Button } from "../farmer/ui/button";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "../farmer/ui/tabs";
import { Separator } from "../farmer/ui/separator";
import { 
  Package2, FileCheck, Clock, CheckCircle, 
  TrendingUp, AlertCircle, MapPin, DollarSign,
  Send, Eye, ThumbsUp, ThumbsDown, Bell, Truck
} from "lucide-react";
import { useState, useEffect } from "react";

const VendorStorageGuard = () => {
  const [openRFQs, setOpenRFQs] = useState<any[]>([]);
  const [myBids, setMyBids] = useState<any[]>([]);
  const [pendingBookings, setPendingBookings] = useState<any[]>([]);
  const [activeBookings, setActiveBookings] = useState<any[]>([]);
  const [completedBookings, setCompletedBookings] = useState<any[]>([]);
  const [certificates, setCertificates] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedRFQ, setSelectedRFQ] = useState<any>(null);
  const [showBidModal, setShowBidModal] = useState(false);
  const [bidFormData, setBidFormData] = useState({
    pricePerQuintal: '',
    etaHours: '',
    notes: ''
  });
  const [selectedBooking, setSelectedBooking] = useState<any>(null);
  const [showConfirmModal, setShowConfirmModal] = useState(false);
  const [confirmNotes, setConfirmNotes] = useState('');
  const [stats, setStats] = useState({
    totalBids: 0,
    acceptedBids: 0,
    activeStorage: 0,
    revenue: 0
  });
  const [vendorId, setVendorId] = useState<string | null>(null);
  const [userId, setUserId] = useState<string | null>(null);
  const [vendorLocations, setVendorLocations] = useState<any[]>([]);
  const [showLocationModal, setShowLocationModal] = useState(false);
  const [locationFormData, setLocationFormData] = useState({
    name: '',
    address: '',
    type: 'warehouse',
    capacityText: '',
    priceText: '',
    latitude: '',
    longitude: '',
    phone: '',
    hours: '24/7',
    facilities: [] as string[]
  });
  const [vendorVehicles, setVendorVehicles] = useState<any[]>([]);
  const [selectedVehicleId, setSelectedVehicleId] = useState<string>('');
  const [pickupDatetime, setPickupDatetime] = useState<string>('');
  const [showVehicleModal, setShowVehicleModal] = useState(false);
  const [vehicleFormData, setVehicleFormData] = useState({
    vehicle_type: 'Truck',
    vehicle_number: '',
    driver_name: '',
    driver_phone: '',
    capacity_kg: ''
  });

  // Booking Details Modal state
  const [selectedBookingForDetails, setSelectedBookingForDetails] = useState<any>(null);
  const [showBookingDetailsModal, setShowBookingDetailsModal] = useState(false);
  const [updatingTransportStatus, setUpdatingTransportStatus] = useState(false);
  const [transportStatusMessage, setTransportStatusMessage] = useState('');

  const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000';

  // Get user ID from session
  const getUserId = (): string | null => {
    try {
      const authUserStr = sessionStorage.getItem('user__' + (sessionStorage.getItem('_agri_tab_id') || ''));
      if (authUserStr) {
        const user = JSON.parse(authUserStr);
        return user.id || user.userId || user.user_id;
      }
    } catch (e) {
      console.error('Error getting user ID:', e);
    }
    return null;
  };

  // Fetch vendor profile to get vendor_id from user_id
  const fetchVendorProfile = async () => {
    const uid = getUserId();
    console.log('🔍 Getting user ID from session:', uid);
    if (!uid) {
      console.error('❌ No user ID found in session');
      return;
    }

    setUserId(uid);

    try {
      console.log('🔄 Fetching vendor profile for user_id:', uid);
      const response = await fetch(`${API_BASE}/storage-guard/vendor-profile?user_id=${uid}`);
      const data = await response.json();
      console.log('📦 Vendor profile response:', data);
      if (data.success && data.vendor) {
        setVendorId(data.vendor.id);
        console.log('✅ Vendor profile loaded - vendor_id:', data.vendor.id);
      } else {
        console.error('❌ Failed to load vendor profile:', data.error);
      }
    } catch (error) {
      console.error('❌ Error fetching vendor profile:', error);
    }
  };

  // Fetch vendor locations
  const fetchVendorLocations = async () => {
    if (!vendorId) return;

    try {
      console.log('🔄 Fetching vendor locations...');
      const response = await fetch(`${API_BASE}/storage-guard/vendor-locations?vendor_id=${vendorId}`);
      const data = await response.json();
      console.log('📍 Vendor locations response:', data);
      if (data.success) {
        setVendorLocations(data.locations || []);
        console.log(`✅ Loaded ${data.locations?.length || 0} locations`);
      }
    } catch (error) {
      console.error('❌ Error fetching locations:', error);
    }
  };

  // Fetch vendor vehicles
  const fetchVendorVehicles = async () => {
    if (!vendorId) {
      console.log('⚠️ Cannot fetch vehicles - no vendorId:', vendorId);
      return;
    }

    try {
      console.log('🔄 Fetching vendor vehicles for vendorId:', vendorId);
      const url = `${API_BASE}/storage-guard/vendor-vehicles?vendor_id=${vendorId}`;
      console.log('📡 API URL:', url);
      
      const response = await fetch(url);
      console.log('📥 Response status:', response.status, response.statusText);
      
      const data = await response.json();
      console.log('🚛 Vendor vehicles response:', data);
      
      if (data.success) {
        const normalizedVehicles = (data.vehicles || []).map((v: any) => ({
          ...v,
          status: (v.status || 'available').toLowerCase(),
        }));
        setVendorVehicles(normalizedVehicles);
        console.log(`✅ Loaded ${normalizedVehicles.length} vehicles:`, normalizedVehicles);
      } else {
        console.error('❌ API returned success=false:', data);
      }
    } catch (error) {
      console.error('❌ Error fetching vehicles:', error);
    }
  };

  // Fetch open RFQs (filtered by vendor's storage types)
  const fetchOpenRFQs = async () => {
    if (!vendorId) {
      console.log('⏸️ Skipping fetchOpenRFQs - no vendorId');
      return;
    }

    try {
      console.log('🔄 Fetching open RFQs for vendor_id:', vendorId);
      const response = await fetch(`${API_BASE}/storage-guard/rfqs?status=OPEN&vendor_id=${vendorId}`);
      const data = await response.json();
      console.log('📦 Open RFQs response:', data);
      if (data.success) {
        // RFQs are now filtered by backend to match vendor's storage types
        setOpenRFQs(data.rfqs || []);
        console.log(`✅ Loaded ${data.rfqs?.length || 0} matching RFQs`);
      }
    } catch (error) {
      console.error('❌ Error fetching RFQs:', error);
    }
  };

  // Fetch vendor's bids
  const fetchMyBids = async () => {
    if (!vendorId) {
      console.log('⏸️ Skipping fetchMyBids - no vendorId');
      return;
    }

    try {
      console.log('🔄 Fetching my bids for vendor_id:', vendorId);
      // Get all bids for this vendor across all RFQs
      const bidsData: any[] = [];
      for (const rfq of openRFQs) {
        const response = await fetch(`${API_BASE}/storage-guard/rfqs/${rfq.id}/bids`);
        const data = await response.json();
        if (data.success && data.bids) {
          const vendorBids = data.bids.filter((bid: any) => bid.vendor_id === vendorId);
          bidsData.push(...vendorBids.map((bid: any) => ({ ...bid, rfq })));
        }
      }
      console.log(`✅ Loaded ${bidsData.length} bids for this vendor`);
      setMyBids(bidsData);
      setStats(prev => ({ ...prev, totalBids: bidsData.length }));
    } catch (error) {
      console.error('❌ Error fetching bids:', error);
    }
  };

  // Fetch vendor's bookings
  const fetchVendorBookings = async () => {
    if (!vendorId) {
      console.log('⏸️ Skipping fetchVendorBookings - no vendorId');
      return;
    }

    try {
      console.log('🔄 Fetching bookings for vendor_id:', vendorId);
      const response = await fetch(`${API_BASE}/storage-guard/vendor-bookings?vendor_id=${vendorId}`);
      
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }
      
      const data = await response.json();
      console.log('📦 Vendor bookings response:', data);
      console.log(`   Total bookings from API: ${data.bookings?.length || 0}`);
      
      if (data.success && data.bookings) {
        const pending = data.bookings.filter((b: any) => 
          (b.booking_status === 'PENDING' || b.booking_status === 'pending') && !b.vendor_confirmed
        );
        const active = data.bookings.filter((b: any) => 
          b.booking_status === 'CONFIRMED' || b.booking_status === 'confirmed' || 
          b.booking_status === 'ACTIVE' || b.booking_status === 'active'
        );
        const completed = data.bookings.filter((b: any) => 
          b.booking_status === 'COMPLETED' || b.booking_status === 'completed'
        );

        console.log(`   📊 Filtered: ${pending.length} pending, ${active.length} active, ${completed.length} completed`);
        
        setPendingBookings(pending);
        setActiveBookings(active);
        setCompletedBookings(completed);

        // Calculate stats
        const totalRevenue = completed.reduce((sum: number, b: any) => sum + (b.total_price || 0), 0);
        const acceptedCount = active.length + completed.length; // Accepted = active + completed bookings
        
        console.log('📊 Stats calculated:', { pending: pending.length, active: active.length, completed: completed.length, acceptedCount, totalRevenue });
        
        setStats(prev => ({
          ...prev,
          acceptedBids: acceptedCount,
          activeStorage: active.length,
          revenue: totalRevenue
        }));
      }
    } catch (error) {
      console.error('Error fetching bookings:', error);
    }
  };

  // Submit bid on RFQ
  const handleSubmitBid = async () => {
    if (!selectedRFQ) return;
    if (!vendorId) {
      alert('Please login as vendor');
      return;
    }

    // Get vendor's storage location
    try {
      const locationsRes = await fetch(`${API_BASE}/storage-guard/locations?vendor_id=${vendorId}&limit=1`);
      const locationsData = await locationsRes.json();
      
      if (!locationsData.success || !locationsData.locations || locationsData.locations.length === 0) {
        alert('No storage location found for your account. Please contact admin to set up your location.');
        return;
      }

      const location = locationsData.locations[0];

      const bidData = {
        vendor_id: vendorId,
        location_id: location.id,
        price_text: `₹${bidFormData.pricePerQuintal}/quintal/month`,
        eta_hours: parseInt(bidFormData.etaHours),
        notes: bidFormData.notes
      };

      const response = await fetch(`${API_BASE}/storage-guard/rfqs/${selectedRFQ.id}/bids`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(bidData)
      });

      if (response.ok) {
        alert('✅ Bid submitted successfully!');
        setShowBidModal(false);
        setBidFormData({ pricePerQuintal: '', etaHours: '', notes: '' });
        fetchMyBids();
        fetchOpenRFQs();
      } else {
        const error = await response.json();
        alert(`Error: ${error.detail || 'Failed to submit bid'}`);
      }
    } catch (error) {
      console.error('Error submitting bid:', error);
      alert('Failed to submit bid');
    }
  };

  // Confirm booking
  const handleConfirmBooking = async (bookingId: string, accept: boolean) => {
    if (!vendorId) return;

    // Validate vehicle selection
    if (accept && !selectedVehicleId) {
      alert('⚠️ Please select a vehicle before confirming the booking. Transport assignment is mandatory.');
      return;
    }

    try {
      const url = `${API_BASE}/storage-guard/bookings/${bookingId}/vendor-confirm?vendor_id=${vendorId}`;
      console.log('📤 Sending vendor-confirm request to:', url);
      console.log('📦 Request body:', { confirmed: accept, notes: confirmNotes, vehicle_id: selectedVehicleId, pickup_datetime: pickupDatetime });
      
      const response = await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          confirmed: accept,
          notes: confirmNotes,
          vehicle_id: selectedVehicleId || null,
          pickup_datetime: pickupDatetime || null
        })
      });

      console.log('📥 Response status:', response.status, response.statusText);

      if (response.ok) {
        const result = await response.json();
        console.log('✅ Booking confirmation successful:', result);
        alert(accept ? `✅ Booking confirmed!${result.transport ? ' Transport assigned!' : ''}` : '❌ Booking rejected');
        setShowConfirmModal(false);
        setConfirmNotes('');
        setSelectedVehicleId('');
        setPickupDatetime('');
        fetchVendorBookings();
      } else {
        const error = await response.json();
        console.error('❌ API error:', response.status, error);
        alert(`Error: ${error.detail || 'Failed to confirm booking'}`);
      }
    } catch (error) {
      console.error('❌ Network/Parse error confirming booking:', error);
      alert(`Failed to confirm booking: ${error instanceof Error ? error.message : 'Unknown error'}`);
    }
  };

  // Complete booking and issue certificate
  const handleCompleteBooking = async (bookingId: string) => {
    try {
      const response = await fetch(
        `${API_BASE}/storage-guard/bookings/${bookingId}/complete`,
        { method: 'POST' }
      );

      if (response.ok) {
        const result = await response.json();
        alert(`✅ Booking completed! Certificate ${result.certificate?.certificate_number} generated.`);
        fetchVendorBookings();
      } else {
        const error = await response.json();
        alert(`Error: ${error.detail || 'Failed to complete booking'}`);
      }
    } catch (error) {
      console.error('Error completing booking:', error);
      alert('Failed to complete booking');
    }
  };

  // Add new vehicle
  const handleAddVehicle = async () => {
    if (!vendorId) return;
    
    // Validation
    if (!vehicleFormData.vehicle_number || !vehicleFormData.driver_name || !vehicleFormData.driver_phone || !vehicleFormData.capacity_kg) {
      alert('Please fill in all required fields');
      return;
    }

    try {
      const response = await fetch(`${API_BASE}/storage-guard/vendor-vehicles`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          vendor_id: vendorId,
          vehicle_type: vehicleFormData.vehicle_type,
          vehicle_number: vehicleFormData.vehicle_number.toUpperCase(),
          driver_name: vehicleFormData.driver_name,
          driver_phone: vehicleFormData.driver_phone,
          capacity_kg: parseFloat(vehicleFormData.capacity_kg)
        })
      });

      if (response.ok) {
        alert('✅ Vehicle added successfully!');
        setShowVehicleModal(false);
        setVehicleFormData({
          vehicle_type: 'Truck',
          vehicle_number: '',
          driver_name: '',
          driver_phone: '',
          capacity_kg: ''
        });
        fetchVendorVehicles();
      } else {
        const error = await response.json();
        alert(`Error: ${error.detail || 'Failed to add vehicle'}`);
      }
    } catch (error) {
      console.error('Error adding vehicle:', error);
      alert('Failed to add vehicle');
    }
  };

  // Create new location
  const handleCreateLocation = async () => {
    if (!vendorId) return;
    
    // Validation
    if (!locationFormData.name || !locationFormData.address || !locationFormData.capacityText || !locationFormData.priceText) {
      alert('Please fill in all required fields');
      return;
    }

    try {
      const newLocation = {
        name: locationFormData.name,
        address: locationFormData.address,
        type: locationFormData.type,
        lat: parseFloat(locationFormData.latitude) || 17.385044, // Default to Hyderabad
        lon: parseFloat(locationFormData.longitude) || 78.486671,
        capacity_text: locationFormData.capacityText,
        price_text: locationFormData.priceText,
        phone: locationFormData.phone,
        hours: locationFormData.hours,
        facilities: locationFormData.facilities
      };

      const response = await fetch(`${API_BASE}/storage-guard/vendor-locations?vendor_id=${vendorId}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(newLocation)
      });

      if (response.ok) {
        alert('✅ Storage location added successfully!');
        setShowLocationModal(false);
        setLocationFormData({
          name: '',
          address: '',
          type: 'warehouse',
          capacityText: '',
          priceText: '',
          latitude: '',
          longitude: '',
          phone: '',
          hours: '24/7',
          facilities: []
        });
        fetchVendorLocations(); // Refresh locations
      } else {
        const error = await response.json();
        alert(`Error: ${error.error || 'Failed to create location'}`);
      }
    } catch (error) {
      console.error('Error creating location:', error);
      alert('Failed to create location');
    }
  };

  useEffect(() => {
    // First fetch vendor profile to get vendor_id
    fetchVendorProfile();
  }, []);

  useEffect(() => {
    // Only fetch data after vendor_id is loaded
    if (!vendorId) return;

    const loadData = async () => {
      setLoading(true);
      await fetchVendorLocations(); // Fetch locations first
      await fetchVendorVehicles(); // Fetch vehicles
      await fetchOpenRFQs();
      await fetchVendorBookings();
      setLoading(false);
    };
    loadData();

    // NOTE: Auto-refresh removed - user can manually refresh if needed
    // To re-enable: uncomment the lines below
    // const interval = setInterval(loadData, 30000);
    // return () => clearInterval(interval);
  }, [vendorId]);

  useEffect(() => {
    if (openRFQs.length > 0 && vendorId) {
      fetchMyBids();
    }
  }, [openRFQs, vendorId]);

  // ===== VENDOR BOOKING DETAILS MODAL COMPONENT =====
  const VendorBookingDetailsModal = () => {
    const [newStatus, setNewStatus] = useState('');
    const [updating, setUpdating] = useState(false);

    if (!showBookingDetailsModal || !selectedBookingForDetails) return null;

    const booking = selectedBookingForDetails;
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
        const response = await fetch(`${API_BASE}/storage-guard/transport/${transport.id}/status`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            vendor_id: vendorId,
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
              onClick={() => setShowBookingDetailsModal(false)}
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
                <Badge variant={
                  booking.booking_status === 'COMPLETED' ? 'outline' :
                  booking.booking_status === 'ACTIVE' ? 'default' :
                  'secondary'
                }>
                  {booking.booking_status}
                </Badge>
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
            onClick={() => setShowBookingDetailsModal(false)}
            className="w-full mt-6 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-medium"
          >
            Close
          </button>
        </div>
      </div>
    );
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Stats Dashboard */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Total Bids</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stats.totalBids}</div>
            <p className="text-xs text-muted-foreground">Active bidding</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Accepted Bids</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-green-600">{stats.acceptedBids}</div>
            <p className="text-xs text-muted-foreground">Won contracts</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Active Storage</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-blue-600">{stats.activeStorage}</div>
            <p className="text-xs text-muted-foreground">Current bookings</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Revenue</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-purple-600">₹{stats.revenue.toLocaleString()}</div>
            <p className="text-xs text-muted-foreground">From completed bookings</p>
          </CardContent>
        </Card>
      </div>

      {/* Main Tabs */}
      <Card>
        <CardHeader>
          <CardTitle>Storage Guard - Vendor Portal</CardTitle>
        </CardHeader>
        <CardContent>
          <Tabs defaultValue="rfqs" className="w-full">
            <TabsList className="grid grid-cols-7 w-full">
              <TabsTrigger value="locations">
                <MapPin className="w-4 h-4 mr-2" />
                Locations ({vendorLocations.length})
              </TabsTrigger>
              <TabsTrigger value="vehicles">
                <Truck className="w-4 h-4 mr-2" />
                Vehicles ({vendorVehicles.length})
              </TabsTrigger>
              <TabsTrigger value="rfqs">
                <Bell className="w-4 h-4 mr-2" />
                RFQs ({openRFQs.length})
              </TabsTrigger>
              <TabsTrigger value="my-bids">
                <Send className="w-4 h-4 mr-2" />
                Bids ({myBids.length})
              </TabsTrigger>
              <TabsTrigger value="pending">
                <Clock className="w-4 h-4 mr-2" />
                Pending ({pendingBookings.length})
              </TabsTrigger>
              <TabsTrigger value="active">
                <Package2 className="w-4 h-4 mr-2" />
                Active ({activeBookings.length})
              </TabsTrigger>
              <TabsTrigger value="completed">
                <CheckCircle className="w-4 h-4 mr-2" />
                Completed ({completedBookings.length})
              </TabsTrigger>
            </TabsList>

            {/* Locations Tab */}
            <TabsContent value="locations" className="space-y-4">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-lg font-semibold">My Storage Locations</h3>
                <Button onClick={() => setShowLocationModal(true)} size="sm">
                  <MapPin className="w-4 h-4 mr-2" />
                  Add Location
                </Button>
              </div>

              {/* Info Banner */}
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-3 mb-4">
                <div className="flex items-start gap-2">
                  <AlertCircle className="w-5 h-5 text-blue-600 mt-0.5" />
                  <div className="flex-1 text-sm text-blue-900">
                    <strong>Smart RFQ Filtering:</strong> You'll only see RFQs that match your storage types. 
                    Add locations with the right storage types (cold_storage, warehouse, etc.) to receive relevant RFQs.
                  </div>
                </div>
              </div>

              {vendorLocations.length === 0 ? (
                <div className="text-center py-12 border border-dashed rounded-lg">
                  <MapPin className="w-12 h-12 text-muted-foreground mx-auto mb-3" />
                  <p className="text-muted-foreground mb-3">No storage locations added yet</p>
                  <Button onClick={() => setShowLocationModal(true)}>
                    Add Your First Location
                  </Button>
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {vendorLocations.map((location) => (
                    <Card key={location.id} className="hover:shadow-md transition-shadow">
                      <CardHeader>
                        <div className="flex justify-between items-start">
                          <div>
                            <CardTitle className="text-lg">{location.name}</CardTitle>
                            <Badge variant="outline" className="mt-2">{location.type || location.location_type}</Badge>
                          </div>
                          {location.is_active && (
                            <Badge className="bg-green-600">Active</Badge>
                          )}
                        </div>
                      </CardHeader>
                      <CardContent className="space-y-3">
                        <div>
                          <p className="text-sm text-muted-foreground flex items-center gap-2">
                            <MapPin className="w-4 h-4" />
                            {location.address}
                          </p>
                        </div>
                        <div className="grid grid-cols-2 gap-4 pt-2">
                          <div>
                            <p className="text-xs text-muted-foreground">Capacity</p>
                            <p className="font-medium">{location.capacity_text || `${location.total_capacity_kg} kg`}</p>
                          </div>
                          <div>
                            <p className="text-xs text-muted-foreground">Pricing</p>
                            <p className="font-medium">{location.price_text || `₹${location.price_per_kg_per_day}/kg/day`}</p>
                          </div>
                        </div>
                        {location.facilities && location.facilities.length > 0 && (
                          <div>
                            <p className="text-xs text-muted-foreground mb-1">Facilities</p>
                            <div className="flex flex-wrap gap-1">
                              {location.facilities.map((facility: string, idx: number) => (
                                <Badge key={idx} variant="secondary" className="text-xs">
                                  {facility}
                                </Badge>
                              ))}
                            </div>
                          </div>
                        )}
                      </CardContent>
                    </Card>
                  ))}
                </div>
              )}
            </TabsContent>

            {/* Vehicles Tab */}
            <TabsContent value="vehicles" className="space-y-4">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-lg font-semibold">My Transport Fleet</h3>
                <Button onClick={() => setShowVehicleModal(true)} size="sm" className="bg-blue-600 hover:bg-blue-700">
                  <Truck className="w-4 h-4 mr-2" />
                  Add Vehicle
                </Button>
              </div>

              {/* Info Banner */}
              <div className="bg-green-50 border border-green-200 rounded-lg p-3 mb-4">
                <div className="flex items-start gap-2">
                  <AlertCircle className="w-5 h-5 text-green-600 mt-0.5" />
                  <div className="flex-1 text-sm text-green-900">
                    <strong>Transport Integration:</strong> Add your vehicles here to assign them when confirming storage bookings. 
                    Farmers will automatically see vehicle and driver details once you assign transport.
                  </div>
                </div>
              </div>

              {vendorVehicles.length === 0 ? (
                <div className="text-center py-12 border border-dashed rounded-lg">
                  <Truck className="w-12 h-12 text-muted-foreground mx-auto mb-3" />
                  <p className="text-muted-foreground mb-3">No vehicles added yet</p>
                  <p className="text-sm text-gray-500 mb-4">Add vehicles to offer transport services with your storage bookings</p>
                  <Button onClick={() => setShowVehicleModal(true)} className="bg-blue-600 hover:bg-blue-700">
                    Add Your First Vehicle
                  </Button>
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {vendorVehicles.map((vehicle) => (
                    <Card key={vehicle.id} className="hover:shadow-md transition-shadow">
                      <CardHeader>
                        <div className="flex justify-between items-start">
                          <div>
                            <CardTitle className="text-lg flex items-center gap-2">
                              <Truck className="w-5 h-5" />
                              {vehicle.vehicle_number}
                            </CardTitle>
                            <p className="text-sm text-muted-foreground mt-1">{vehicle.vehicle_type}</p>
                          </div>
                          <Badge className={vehicle.status === 'available' ? 'bg-green-600' : 'bg-yellow-600'}>
                            {vehicle.status === 'available' ? 'Available' : vehicle.status}
                          </Badge>
                        </div>
                      </CardHeader>
                      <CardContent className="space-y-3">
                        <div className="grid grid-cols-2 gap-4">
                          <div>
                            <p className="text-xs text-muted-foreground">Driver</p>
                            <p className="font-medium">{vehicle.driver_name}</p>
                          </div>
                          <div>
                            <p className="text-xs text-muted-foreground">Contact</p>
                            <p className="font-medium">{vehicle.driver_phone}</p>
                          </div>
                        </div>
                        <div>
                          <p className="text-xs text-muted-foreground">Capacity</p>
                          <p className="font-medium">{vehicle.capacity_kg || vehicle.capacity_quintal * 100} kg</p>
                        </div>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              )}
            </TabsContent>

            {/* Open RFQs Tab */}
            <TabsContent value="rfqs" className="space-y-4">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-lg font-semibold">Available RFQs for Bidding</h3>
                <Button onClick={fetchOpenRFQs} variant="outline" size="sm">
                  <TrendingUp className="w-4 h-4 mr-2" />
                  Refresh
                </Button>
              </div>

              {openRFQs.length === 0 ? (
                <div className="text-center py-12 border border-dashed rounded-lg">
                  <AlertCircle className="w-12 h-12 text-muted-foreground mx-auto mb-3" />
                  <p className="text-muted-foreground">No open RFQs available</p>
                </div>
              ) : (
                <div className="space-y-3">
                  {openRFQs.map((rfq) => {
                    const quintals = rfq.quantity_kg / 100;
                    const months = Math.ceil(rfq.duration_days / 30);
                    
                    return (
                      <div key={rfq.id} className="p-4 border rounded-lg hover:shadow-md transition-shadow">
                        <div className="flex justify-between items-start mb-3">
                          <div>
                            <h4 className="font-semibold text-lg">{rfq.crop}</h4>
                            <p className="text-sm text-muted-foreground">
                              RFQ #{rfq.id.substring(0, 8)}... • {new Date(rfq.created_at).toLocaleDateString()}
                            </p>
                          </div>
                          <Badge variant="outline" className="bg-green-50">OPEN</Badge>
                        </div>

                        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-3">
                          <div>
                            <p className="text-xs text-muted-foreground">Quantity</p>
                            <p className="font-medium">{rfq.quantity_kg} kg ({quintals} quintals)</p>
                          </div>
                          <div>
                            <p className="text-xs text-muted-foreground">Duration</p>
                            <p className="font-medium">{rfq.duration_days} days ({months} months)</p>
                          </div>
                          <div>
                            <p className="text-xs text-muted-foreground">Storage Type Required</p>
                            <Badge variant="secondary" className="bg-blue-100 text-blue-800">
                              {rfq.storage_type === 'cold_storage' ? '❄️ Cold Storage' : 
                               rfq.storage_type === 'warehouse' ? '📦 Warehouse' :
                               rfq.storage_type === 'cold' ? '❄️ Cold Storage' : 
                               rfq.storage_type === 'dry' ? '🌾 Dry Storage' : 
                               rfq.storage_type}
                            </Badge>
                          </div>
                          <div>
                            <p className="text-xs text-muted-foreground">Budget</p>
                            <p className="font-medium">₹{rfq.max_budget?.toLocaleString() || 'N/A'}</p>
                          </div>
                        </div>

                        <Separator className="my-3" />

                        <div className="flex justify-between items-center">
                          <div className="text-sm text-muted-foreground">
                            <MapPin className="w-3 h-3 inline mr-1" />
                            Location: {rfq.origin_lat?.toFixed(2)}, {rfq.origin_lon?.toFixed(2)}
                          </div>
                          <Button
                            onClick={() => {
                              setSelectedRFQ(rfq);
                              setShowBidModal(true);
                            }}
                            className="bg-blue-600 hover:bg-blue-700"
                          >
                            <Send className="w-4 h-4 mr-2" />
                            Submit Bid
                          </Button>
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}
            </TabsContent>

            {/* My Bids Tab */}
            <TabsContent value="my-bids" className="space-y-4">
              <h3 className="text-lg font-semibold">My Submitted Bids</h3>

              {myBids.length === 0 ? (
                <div className="text-center py-12 border border-dashed rounded-lg">
                  <Send className="w-12 h-12 text-muted-foreground mx-auto mb-3" />
                  <p className="text-muted-foreground">No bids submitted yet</p>
                </div>
              ) : (
                <div className="space-y-3">
                  {myBids.map((bid) => (
                    <div key={bid.id} className="p-4 border rounded-lg">
                      <div className="flex justify-between items-start mb-2">
                        <div>
                          <h4 className="font-semibold">{bid.rfq?.crop || 'Unknown Crop'}</h4>
                          <p className="text-sm text-muted-foreground">
                            Bid #{bid.id.substring(0, 8)}... • {new Date(bid.created_at).toLocaleDateString()}
                          </p>
                        </div>
                        <Badge variant="secondary">Pending Review</Badge>
                      </div>

                      <div className="grid grid-cols-3 gap-4">
                        <div>
                          <p className="text-xs text-muted-foreground">Your Price</p>
                          <p className="font-bold text-lg text-green-600">{bid.price_text}</p>
                        </div>
                        <div>
                          <p className="text-xs text-muted-foreground">ETA</p>
                          <p className="font-medium">{bid.eta_hours} hours</p>
                        </div>
                        <div>
                          <p className="text-xs text-muted-foreground">RFQ Budget</p>
                          <p className="font-medium">₹{bid.rfq?.max_budget?.toLocaleString() || 'N/A'}</p>
                        </div>
                      </div>

                      {bid.notes && (
                        <div className="mt-3 p-2 bg-muted/50 rounded text-sm">
                          <strong>Notes:</strong> {bid.notes}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </TabsContent>

            {/* Pending Bookings Tab */}
            <TabsContent value="pending" className="space-y-4">
              <h3 className="text-lg font-semibold">Bookings Awaiting Your Confirmation</h3>

              {pendingBookings.length === 0 ? (
                <div className="text-center py-12 border border-dashed rounded-lg">
                  <Clock className="w-12 h-12 text-muted-foreground mx-auto mb-3" />
                  <p className="text-muted-foreground">No pending bookings</p>
                </div>
              ) : (
                <div className="space-y-3">
                  {pendingBookings.map((booking) => (
                    <div 
                      key={booking.id} 
                      onClick={() => {
                        setSelectedBookingForDetails(booking);
                        setShowBookingDetailsModal(true);
                      }}
                      className="p-4 border rounded-lg bg-yellow-50 hover:shadow-md transition-all cursor-pointer"
                    >
                      <div className="flex justify-between items-start mb-3">
                        <div>
                          <h4 className="font-semibold text-lg">{booking.crop_type}</h4>
                          <p className="text-sm text-muted-foreground">
                            Booking #{booking.id.substring(0, 8)}...
                          </p>
                          {booking.farmer_name && (
                            <p className="text-sm font-medium text-blue-600 mt-1">
                              👤 Farmer: {booking.farmer_name}
                              {booking.farmer_phone && ` • 📞 ${booking.farmer_phone}`}
                            </p>
                          )}
                        </div>
                        <Badge className="bg-yellow-600">PENDING CONFIRMATION</Badge>
                      </div>

                      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-3">
                        <div>
                          <p className="text-xs text-muted-foreground">Quantity</p>
                          <p className="font-medium">{booking.quantity_kg} kg</p>
                        </div>
                        <div>
                          <p className="text-xs text-muted-foreground">Duration</p>
                          <p className="font-medium">{booking.duration_days} days</p>
                        </div>
                        <div>
                          <p className="text-xs text-muted-foreground">Start Date</p>
                          <p className="font-medium">{booking.start_date ? new Date(booking.start_date).toLocaleDateString('en-IN', {timeZone: 'Asia/Kolkata'}) : '—'}</p>
                        </div>
                        <div>
                          <p className="text-xs text-muted-foreground">Total Amount</p>
                          <p className="font-bold text-lg text-green-600">₹{booking.total_price?.toLocaleString()}</p>
                        </div>
                      </div>

                      <Separator className="my-3" />

                      <div className="flex gap-2">
                        <Button
                          onClick={() => {
                            setSelectedBooking(booking);
                            setShowConfirmModal(true);
                          }}
                          className="flex-1 bg-green-600 hover:bg-green-700"
                        >
                          <ThumbsUp className="w-4 h-4 mr-2" />
                          Accept Booking
                        </Button>
                        <Button
                          onClick={() => handleConfirmBooking(booking.id, false)}
                          variant="destructive"
                          className="flex-1"
                        >
                          <ThumbsDown className="w-4 h-4 mr-2" />
                          Reject
                        </Button>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </TabsContent>

            {/* Active Bookings Tab */}
            <TabsContent value="active" className="space-y-4">
              <h3 className="text-lg font-semibold">Currently Active Storage Bookings</h3>

              {activeBookings.length === 0 ? (
                <div className="text-center py-12 border border-dashed rounded-lg">
                  <Package2 className="w-12 h-12 text-muted-foreground mx-auto mb-3" />
                  <p className="text-muted-foreground">No active bookings</p>
                </div>
              ) : (
                <div className="space-y-3">
                  {activeBookings.map((booking) => {
                    const daysRemaining = Math.ceil(
                      (new Date(booking.end_date).getTime() - new Date().getTime()) / (1000 * 60 * 60 * 24)
                    );

                    return (
                      <div 
                        key={booking.id} 
                        onClick={() => {
                          setSelectedBookingForDetails(booking);
                          setShowBookingDetailsModal(true);
                        }}
                        className="p-4 border rounded-lg bg-blue-50 hover:shadow-md transition-all cursor-pointer"
                      >
                        <div className="flex justify-between items-start mb-3">
                          <div>
                            <h4 className="font-semibold text-lg">{booking.crop_type}</h4>
                            <p className="text-sm text-muted-foreground">
                              Booking #{booking.id.substring(0, 8)}...
                            </p>
                            {booking.farmer_name && (
                              <p className="text-sm font-medium text-blue-600 mt-1">
                                👤 Farmer: {booking.farmer_name}
                                {booking.farmer_phone && ` • 📞 ${booking.farmer_phone}`}
                              </p>
                            )}
                          </div>
                          <Badge className="bg-blue-600">ACTIVE</Badge>
                        </div>

                        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-3">
                          <div>
                            <p className="text-xs text-muted-foreground">Quantity</p>
                            <p className="font-medium">{booking.quantity_kg} kg</p>
                          </div>
                          <div>
                            <p className="text-xs text-muted-foreground">Days Remaining</p>
                            <p className="font-medium">{daysRemaining > 0 ? daysRemaining : 0} days</p>
                          </div>
                          <div>
                            <p className="text-xs text-muted-foreground">End Date</p>
                            <p className="font-medium">{booking.end_date ? new Date(booking.end_date).toLocaleDateString('en-IN', {timeZone: 'Asia/Kolkata'}) : '—'}</p>
                          </div>
                          <div>
                            <p className="text-xs text-muted-foreground">Amount</p>
                            <p className="font-bold text-lg text-green-600">₹{booking.total_price?.toLocaleString()}</p>
                          </div>
                        </div>

                        {booking.special_requirements && (
                          <div className="mb-3 p-2 bg-white rounded text-sm">
                            <strong>Special Requirements:</strong> {booking.special_requirements}
                          </div>
                        )}

                        <Separator className="my-3" />

                        <div className="flex gap-2">
                          <Button
                            onClick={() => handleCompleteBooking(booking.id)}
                            className="bg-green-600 hover:bg-green-700"
                          >
                            <FileCheck className="w-4 h-4 mr-2" />
                            {daysRemaining > 0 ? `Complete Early & Issue Certificate` : 'Mark Complete & Issue Certificate'}
                          </Button>
                          <Button variant="outline">
                            <Eye className="w-4 h-4 mr-2" />
                            View Details
                          </Button>
                        </div>
                        
                        {daysRemaining > 0 && (
                          <p className="text-xs text-amber-600 mt-2">
                            ⚠️ Storage period ends in {daysRemaining} days. Early completion available for testing.
                          </p>
                        )}
                      </div>
                    );
                  })}
                </div>
              )}
            </TabsContent>

            {/* Completed Bookings Tab */}
            <TabsContent value="completed" className="space-y-4">
              <h3 className="text-lg font-semibold">Completed Storage Services</h3>

              {completedBookings.length === 0 ? (
                <div className="text-center py-12 border border-dashed rounded-lg">
                  <CheckCircle className="w-12 h-12 text-muted-foreground mx-auto mb-3" />
                  <p className="text-muted-foreground">No completed bookings yet</p>
                </div>
              ) : (
                <div className="space-y-3">
                  {completedBookings.map((booking) => (
                    <div 
                      key={booking.id} 
                      onClick={() => {
                        setSelectedBookingForDetails(booking);
                        setShowBookingDetailsModal(true);
                      }}
                      className="p-4 border rounded-lg bg-green-50 hover:shadow-md transition-all cursor-pointer"
                    >
                      <div className="flex justify-between items-start mb-3">
                        <div>
                          <h4 className="font-semibold text-lg">{booking.crop_type}</h4>
                          <p className="text-sm text-muted-foreground">
                            Completed on {booking.end_date ? new Date(booking.end_date).toLocaleDateString('en-IN', {timeZone: 'Asia/Kolkata'}) : '—'}
                          </p>
                        </div>
                        <Badge className="bg-green-600">COMPLETED</Badge>
                      </div>

                      <div className="grid grid-cols-3 gap-4">
                        <div>
                          <p className="text-xs text-muted-foreground">Quantity Stored</p>
                          <p className="font-medium">{booking.quantity_kg} kg</p>
                        </div>
                        <div>
                          <p className="text-xs text-muted-foreground">Duration</p>
                          <p className="font-medium">{booking.duration_days} days</p>
                        </div>
                        <div>
                          <p className="text-xs text-muted-foreground">Revenue</p>
                          <p className="font-bold text-lg text-green-600">₹{booking.total_price?.toLocaleString()}</p>
                        </div>
                      </div>

                      {booking.certificate_id && (
                        <div className="mt-3 p-2 bg-white rounded flex items-center gap-2">
                          <FileCheck className="w-4 h-4 text-green-600" />
                          <span className="text-sm">Certificate #{booking.certificate_id.substring(0, 8)}... issued</span>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </TabsContent>
          </Tabs>
        </CardContent>
      </Card>

      {/* Bid Submission Modal */}
      {showBidModal && selectedRFQ && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-lg max-w-2xl w-full p-6">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-2xl font-bold">Submit Bid for {selectedRFQ.crop}</h2>
              <Button variant="ghost" onClick={() => setShowBidModal(false)}>✕</Button>
            </div>

            <div className="space-y-4">
              <div className="p-4 bg-muted/50 rounded-lg">
                <h3 className="font-semibold mb-2">RFQ Details</h3>
                <div className="grid grid-cols-2 gap-2 text-sm">
                  <div>Quantity: {selectedRFQ.quantity_kg} kg</div>
                  <div>Duration: {selectedRFQ.duration_days} days</div>
                  <div>Storage Type: {selectedRFQ.storage_type}</div>
                  <div>Budget: ₹{selectedRFQ.max_budget?.toLocaleString()}</div>
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">Price per Quintal per Month (₹)</label>
                <input
                  type="number"
                  className="w-full px-3 py-2 border rounded-lg"
                  placeholder="e.g., 500"
                  value={bidFormData.pricePerQuintal}
                  onChange={(e) => setBidFormData({ ...bidFormData, pricePerQuintal: e.target.value })}
                />
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">ETA (Hours)</label>
                <input
                  type="number"
                  className="w-full px-3 py-2 border rounded-lg"
                  placeholder="e.g., 24"
                  value={bidFormData.etaHours}
                  onChange={(e) => setBidFormData({ ...bidFormData, etaHours: e.target.value })}
                />
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">Additional Notes</label>
                <textarea
                  className="w-full px-3 py-2 border rounded-lg"
                  rows={3}
                  placeholder="Special facilities, certifications, etc."
                  value={bidFormData.notes}
                  onChange={(e) => setBidFormData({ ...bidFormData, notes: e.target.value })}
                />
              </div>

              {bidFormData.pricePerQuintal && (
                <div className="p-4 bg-blue-50 rounded-lg">
                  <h4 className="font-semibold mb-2">Estimated Total</h4>
                  <p className="text-2xl font-bold text-blue-600">
                    ₹{(
                      (selectedRFQ.quantity_kg / 100) * 
                      parseFloat(bidFormData.pricePerQuintal) * 
                      Math.ceil(selectedRFQ.duration_days / 30)
                    ).toLocaleString()}
                  </p>
                </div>
              )}

              <div className="flex gap-2">
                <Button variant="outline" onClick={() => setShowBidModal(false)} className="flex-1">
                  Cancel
                </Button>
                <Button 
                  onClick={handleSubmitBid} 
                  className="flex-1 bg-blue-600 hover:bg-blue-700"
                  disabled={!bidFormData.pricePerQuintal || !bidFormData.etaHours}
                >
                  <Send className="w-4 h-4 mr-2" />
                  Submit Bid
                </Button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Booking Confirmation Modal */}
      {showConfirmModal && selectedBooking && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-lg max-w-2xl w-full p-6">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-2xl font-bold">Confirm Booking & Assign Transport</h2>
              <Button variant="ghost" onClick={() => setShowConfirmModal(false)}>✕</Button>
            </div>

            <div className="space-y-4">
              <div className="p-4 bg-muted/50 rounded-lg">
                <h3 className="font-semibold mb-2">Booking Details</h3>
                <div className="grid grid-cols-2 gap-2 text-sm">
                  <div>Crop: {selectedBooking.crop_type}</div>
                  <div>Quantity: {selectedBooking.quantity_kg} kg</div>
                  <div>Duration: {selectedBooking.duration_days} days</div>
                  <div>Amount: ₹{selectedBooking.total_price?.toLocaleString()}</div>
                </div>
              </div>

              <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                <h3 className="font-semibold mb-3 flex items-center gap-2">
                  <Truck className="w-5 h-5 text-red-600" />
                  Assign Transport (Required)
                </h3>
                <div className="space-y-3">
                  <div>
                    <label className="block text-sm font-medium mb-2">Select Vehicle *</label>
                    <select
                      className="w-full px-3 py-2 border rounded-lg"
                      value={selectedVehicleId}
                      onChange={(e) => setSelectedVehicleId(e.target.value)}
                      required
                    >
                      <option value="">-- Select a vehicle --</option>
                      {vendorVehicles
                        .filter((v) => (v.status || '').toLowerCase() === 'available')
                        .map((vehicle) => (
                        <option key={vehicle.id} value={vehicle.id}>
                          {vehicle.vehicle_type} - {vehicle.vehicle_number} (Driver: {vehicle.driver_name})
                        </option>
                      ))}
                    </select>
                    {!selectedVehicleId && <p className="text-xs text-red-600 mt-1">⚠️ Vehicle selection is required</p>}
                  </div>

                  {selectedVehicleId && (
                    <div>
                      <label className="block text-sm font-medium mb-2">Pickup Date & Time</label>
                      <input
                        type="datetime-local"
                        className="w-full px-3 py-2 border rounded-lg"
                        value={pickupDatetime}
                        onChange={(e) => setPickupDatetime(e.target.value)}
                        min={new Date().toISOString().slice(0, 16)}
                      />
                    </div>
                  )}
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">Confirmation Notes (Optional)</label>
                <textarea
                  className="w-full px-3 py-2 border rounded-lg"
                  rows={3}
                  placeholder="Storage instructions, pickup details, etc."
                  value={confirmNotes}
                  onChange={(e) => setConfirmNotes(e.target.value)}
                />
              </div>

              <div className="bg-red-50 border border-red-200 rounded-lg p-3">
                <p className="text-sm text-red-900">
                  <strong>⚠️ Important:</strong> You must assign a transport vehicle to complete the booking confirmation. Farmers rely on your transport service for pickup.
                </p>
              </div>

              <div className="flex gap-2">
                <Button variant="outline" onClick={() => setShowConfirmModal(false)} className="flex-1">
                  Cancel
                </Button>
                <Button 
                  onClick={() => handleConfirmBooking(selectedBooking.id, true)} 
                  className="flex-1 bg-green-600 hover:bg-green-700"
                  disabled={!selectedVehicleId}
                >
                  <ThumbsUp className="w-4 h-4 mr-2" />
                  Confirm & Assign Transport
                </Button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Add Location Modal */}
      {showLocationModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4 overflow-y-auto">
          <div className="bg-white rounded-lg max-w-3xl w-full p-6 my-8">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-2xl font-bold">Add Storage Location</h2>
              <Button variant="ghost" onClick={() => setShowLocationModal(false)}>✕</Button>
            </div>

            <div className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium mb-2">Location Name *</label>
                  <input
                    type="text"
                    className="w-full px-3 py-2 border rounded-lg"
                    placeholder="e.g., Main Warehouse - Hyderabad"
                    value={locationFormData.name}
                    onChange={(e) => setLocationFormData({ ...locationFormData, name: e.target.value })}
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium mb-2">Storage Type *</label>
                  <select
                    className="w-full px-3 py-2 border rounded-lg"
                    value={locationFormData.type}
                    onChange={(e) => setLocationFormData({ ...locationFormData, type: e.target.value })}
                  >
                    <option value="warehouse">Warehouse</option>
                    <option value="cold_storage">Cold Storage</option>
                    <option value="silo">Silo</option>
                    <option value="godown">Godown</option>
                  </select>
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">Address *</label>
                <textarea
                  className="w-full px-3 py-2 border rounded-lg"
                  rows={2}
                  placeholder="Complete address with pincode"
                  value={locationFormData.address}
                  onChange={(e) => setLocationFormData({ ...locationFormData, address: e.target.value })}
                />
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium mb-2">Capacity *</label>
                  <input
                    type="text"
                    className="w-full px-3 py-2 border rounded-lg"
                    placeholder="e.g., 10,000 kg (10 tons)"
                    value={locationFormData.capacityText}
                    onChange={(e) => setLocationFormData({ ...locationFormData, capacityText: e.target.value })}
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium mb-2">Pricing *</label>
                  <input
                    type="text"
                    className="w-full px-3 py-2 border rounded-lg"
                    placeholder="e.g., ₹0.50/kg/day"
                    value={locationFormData.priceText}
                    onChange={(e) => setLocationFormData({ ...locationFormData, priceText: e.target.value })}
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium mb-2">Latitude (Optional)</label>
                  <input
                    type="text"
                    className="w-full px-3 py-2 border rounded-lg"
                    placeholder="e.g., 17.385044"
                    value={locationFormData.latitude}
                    onChange={(e) => setLocationFormData({ ...locationFormData, latitude: e.target.value })}
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium mb-2">Longitude (Optional)</label>
                  <input
                    type="text"
                    className="w-full px-3 py-2 border rounded-lg"
                    placeholder="e.g., 78.486671"
                    value={locationFormData.longitude}
                    onChange={(e) => setLocationFormData({ ...locationFormData, longitude: e.target.value })}
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium mb-2">Contact Phone</label>
                  <input
                    type="text"
                    className="w-full px-3 py-2 border rounded-lg"
                    placeholder="e.g., +91-1234567890"
                    value={locationFormData.phone}
                    onChange={(e) => setLocationFormData({ ...locationFormData, phone: e.target.value })}
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium mb-2">Operating Hours</label>
                  <input
                    type="text"
                    className="w-full px-3 py-2 border rounded-lg"
                    placeholder="e.g., 24/7 or 9 AM - 6 PM"
                    value={locationFormData.hours}
                    onChange={(e) => setLocationFormData({ ...locationFormData, hours: e.target.value })}
                  />
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">Facilities (comma-separated)</label>
                <input
                  type="text"
                  className="w-full px-3 py-2 border rounded-lg"
                  placeholder="e.g., climate_control, security, pest_control"
                  onChange={(e) => {
                    const facilities = e.target.value.split(',').map(f => f.trim()).filter(f => f);
                    setLocationFormData({ ...locationFormData, facilities });
                  }}
                />
              </div>

              <div className="p-3 bg-blue-50 rounded-lg text-sm">
                <p className="font-medium text-blue-800 mb-1">📍 Location Tips:</p>
                <ul className="text-blue-700 space-y-1 ml-4">
                  <li>• Provide accurate address for farmer visibility</li>
                  <li>• Add coordinates for better location-based matching</li>
                  <li>• List all facilities to attract more bids</li>
                </ul>
              </div>

              <div className="flex gap-2 pt-2">
                <Button variant="outline" onClick={() => setShowLocationModal(false)} className="flex-1">
                  Cancel
                </Button>
                <Button 
                  onClick={handleCreateLocation} 
                  className="flex-1 bg-green-600 hover:bg-green-700"
                  disabled={!locationFormData.name || !locationFormData.address || !locationFormData.capacityText || !locationFormData.priceText}
                >
                  <MapPin className="w-4 h-4 mr-2" />
                  Add Location
                </Button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Add Vehicle Modal */}
      {showVehicleModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-lg max-w-2xl w-full p-6">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-2xl font-bold">Add Transport Vehicle</h2>
              <Button variant="ghost" onClick={() => setShowVehicleModal(false)}>✕</Button>
            </div>

            <div className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium mb-2">Vehicle Type *</label>
                  <select
                    className="w-full px-3 py-2 border rounded-lg"
                    value={vehicleFormData.vehicle_type}
                    onChange={(e) => setVehicleFormData({...vehicleFormData, vehicle_type: e.target.value})}
                  >
                    <option value="Truck">Truck</option>
                    <option value="Mini Truck">Mini Truck</option>
                    <option value="Pickup">Pickup</option>
                    <option value="Tempo">Tempo</option>
                    <option value="Trailer">Trailer</option>
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium mb-2">Vehicle Number *</label>
                  <input
                    type="text"
                    className="w-full px-3 py-2 border rounded-lg uppercase"
                    placeholder="TN-01-AB-1234"
                    value={vehicleFormData.vehicle_number}
                    onChange={(e) => setVehicleFormData({...vehicleFormData, vehicle_number: e.target.value})}
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium mb-2">Driver Name *</label>
                  <input
                    type="text"
                    className="w-full px-3 py-2 border rounded-lg"
                    placeholder="Driver's full name"
                    value={vehicleFormData.driver_name}
                    onChange={(e) => setVehicleFormData({...vehicleFormData, driver_name: e.target.value})}
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium mb-2">Driver Phone *</label>
                  <input
                    type="tel"
                    className="w-full px-3 py-2 border rounded-lg"
                    placeholder="9876543210"
                    value={vehicleFormData.driver_phone}
                    onChange={(e) => setVehicleFormData({...vehicleFormData, driver_phone: e.target.value})}
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium mb-2">Capacity (kg) *</label>
                  <input
                    type="number"
                    className="w-full px-3 py-2 border rounded-lg"
                    placeholder="5000"
                    value={vehicleFormData.capacity_kg}
                    onChange={(e) => setVehicleFormData({...vehicleFormData, capacity_kg: e.target.value})}
                  />
                </div>
              </div>

              <div className="bg-blue-50 border border-blue-200 rounded-lg p-3">
                <p className="text-sm text-blue-900">
                  <strong>Note:</strong> Once added, this vehicle will be available for assignment when confirming storage bookings. 
                  Farmers will see the vehicle and driver details automatically.
                </p>
              </div>

              <div className="flex gap-2">
                <Button variant="outline" onClick={() => setShowVehicleModal(false)} className="flex-1">
                  Cancel
                </Button>
                <Button 
                  onClick={handleAddVehicle} 
                  className="flex-1 bg-blue-600 hover:bg-blue-700"
                  disabled={!vehicleFormData.vehicle_number || !vehicleFormData.driver_name || !vehicleFormData.driver_phone || !vehicleFormData.capacity_kg}
                >
                  <Truck className="w-4 h-4 mr-2" />
                  Add Vehicle
                </Button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Vendor Booking Details Modal */}
      <VendorBookingDetailsModal />
    </div>
  );
};

export default VendorStorageGuard;
