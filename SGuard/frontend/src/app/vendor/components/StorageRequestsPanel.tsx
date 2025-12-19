'use client';

import { useState, useEffect } from 'react';
import RequestCard from './RequestCard';
import toast from 'react-hot-toast';
import { FiRefreshCw } from 'react-icons/fi';
import { getUser } from '@/lib/auth';

export default function StorageRequestsPanel() {
  const [bookings, setBookings] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [filter, setFilter] = useState<'all' | 'pending' | 'confirmed' | 'active' | 'completed'>('all');
  const [vendorId, setVendorId] = useState<string | null>(null);

  // Fetch vendor profile on mount
  useEffect(() => {
    const fetchVendorProfile = async () => {
      try {
        const user = getUser();
        if (!user || !user.id) {
          setLoading(false);
          return;
        }

        const response = await fetch(`http://localhost:8000/api/vendor/profile/${user.id}`, {
          headers: {
            'Content-Type': 'application/json',
          },
        });

        if (!response.ok) {
          if (response.status === 404) {
            setLoading(false);
            return;
          }
          throw new Error('Failed to fetch vendor profile');
        }

        const data = await response.json();
        setVendorId(data.id);
      } catch (error) {
        console.error('Error fetching vendor profile:', error);
        toast.error('Failed to load vendor profile');
      }
    };

    fetchVendorProfile();
  }, []);

  // Fetch bookings
  const fetchBookings = async (isRefresh = false) => {
    if (!vendorId) return;

    if (isRefresh) {
      setRefreshing(true);
    } else {
      setLoading(true);
    }

    try {
      const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000';
      const response = await fetch(`${API_BASE}/storage-guard/vendor-bookings?vendor_id=${vendorId}`, {
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error('Failed to fetch bookings');
      }

      const data = await response.json();
      setBookings(Array.isArray(data) ? data : []);
    } catch (error) {
      console.error('Error fetching bookings:', error);
      toast.error('Failed to load storage requests');
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    if (vendorId) {
      fetchBookings();
      
      // Auto-refresh every 30 seconds
      const interval = setInterval(() => fetchBookings(true), 30000);
      return () => clearInterval(interval);
    }
  }, [vendorId]);

  // Filter bookings
  const filteredBookings = bookings.filter(booking => {
    if (filter === 'all') return true;
    return booking.booking_status?.toLowerCase() === filter;
  });

  // Get counts
  const counts = {
    all: bookings.length,
    pending: bookings.filter(b => b.booking_status?.toLowerCase() === 'pending').length,
    confirmed: bookings.filter(b => b.booking_status?.toLowerCase() === 'confirmed').length,
    active: bookings.filter(b => b.booking_status?.toLowerCase() === 'active').length,
    completed: bookings.filter(b => b.booking_status?.toLowerCase() === 'completed').length,
  };

  // Handle actions
  const handleAction = async (action: string, bookingId: string) => {
    if (action === 'accept') {
      await handleAccept(bookingId);
    } else if (action === 'reject') {
      await handleReject(bookingId);
    } else if (action === 'complete') {
      await handleComplete(bookingId);
    } else if (action === 'view') {
      // Open detail modal (can be enhanced later)
      const booking = bookings.find(b => b.id === bookingId);
      if (booking) {
        alert(`Booking Details:\n\nID: ${booking.id}\nCrop: ${booking.crop_type}\nQuantity: ${booking.quantity_kg} kg\nStatus: ${booking.booking_status}`);
      }
    }
  };

  const handleAccept = async (bookingId: string) => {
    if (!vendorId) {
      toast.error('Vendor ID not found');
      return;
    }

    try {
      const response = await fetch(
        `http://localhost:8000/api/storage-guard/bookings/${bookingId}/vendor-confirm?vendor_id=${vendorId}&confirmed=true`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
        }
      );

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Failed to accept booking');
      }

      toast.success('✅ Booking accepted successfully!');
      fetchBookings(true);
    } catch (error: any) {
      console.error('Error accepting booking:', error);
      toast.error(error.message || 'Failed to accept booking');
    }
  };

  const handleReject = async (bookingId: string) => {
    if (!vendorId) {
      toast.error('Vendor ID not found');
      return;
    }

    if (!confirm('Are you sure you want to reject this booking?')) {
      return;
    }

    try {
      const response = await fetch(
        `http://localhost:8000/api/storage-guard/bookings/${bookingId}/vendor-confirm?vendor_id=${vendorId}&confirmed=false`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
        }
      );

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Failed to reject booking');
      }

      toast.success('Booking rejected');
      fetchBookings(true);
    } catch (error: any) {
      console.error('Error rejecting booking:', error);
      toast.error(error.message || 'Failed to reject booking');
    }
  };

  const handleComplete = async (bookingId: string) => {
    if (!confirm('Mark this storage as complete? This will trigger certificate generation.')) {
      return;
    }

    try {
      const response = await fetch(
        `http://localhost:8000/api/storage-guard/bookings/${bookingId}/complete`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
        }
      );

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Failed to complete booking');
      }

      toast.success('✅ Booking marked as complete! Certificate will be generated within 15 minutes.');
      fetchBookings(true);
    } catch (error: any) {
      console.error('Error completing booking:', error);
      toast.error(error.message || 'Failed to complete booking');
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center py-16">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
        <span className="ml-3 text-gray-600">Loading storage requests...</span>
      </div>
    );
  }

  return (
    <div>
      <div className="mb-6">
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-2xl font-bold text-gray-800">Storage Requests</h2>
          <button
            onClick={() => fetchBookings(true)}
            disabled={refreshing}
            className="flex items-center px-4 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600 transition disabled:opacity-50"
          >
            <FiRefreshCw className={`mr-2 ${refreshing ? 'animate-spin' : ''}`} />
            {refreshing ? 'Refreshing...' : 'Refresh'}
          </button>
        </div>
        
        {/* Filter tabs */}
        <div className="flex space-x-2 overflow-x-auto pb-2">
          <button
            onClick={() => setFilter('all')}
            className={`px-4 py-2 rounded-md whitespace-nowrap transition ${
              filter === 'all'
                ? 'bg-blue-500 text-white shadow-md'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            All ({counts.all})
          </button>
          <button
            onClick={() => setFilter('pending')}
            className={`px-4 py-2 rounded-md whitespace-nowrap transition ${
              filter === 'pending'
                ? 'bg-yellow-500 text-white shadow-md'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            🟡 Pending ({counts.pending})
          </button>
          <button
            onClick={() => setFilter('confirmed')}
            className={`px-4 py-2 rounded-md whitespace-nowrap transition ${
              filter === 'confirmed'
                ? 'bg-blue-500 text-white shadow-md'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            🔵 Confirmed ({counts.confirmed})
          </button>
          <button
            onClick={() => setFilter('active')}
            className={`px-4 py-2 rounded-md whitespace-nowrap transition ${
              filter === 'active'
                ? 'bg-blue-600 text-white shadow-md'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            🔵 Active ({counts.active})
          </button>
          <button
            onClick={() => setFilter('completed')}
            className={`px-4 py-2 rounded-md whitespace-nowrap transition ${
              filter === 'completed'
                ? 'bg-green-500 text-white shadow-md'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            ✅ Completed ({counts.completed})
          </button>
        </div>
      </div>

      {/* Booking grid */}
      {filteredBookings.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {filteredBookings.map(booking => (
            <RequestCard
              key={booking.id}
              type="storage"
              id={booking.id}
              title={`${booking.crop_type} Storage`}
              requester={booking.farmer_name || 'Farmer'}
              date={booking.created_at}
              status={booking.booking_status?.toLowerCase() || 'pending'}
              details={{
                crop: booking.crop_type,
                quantity_kg: booking.quantity_kg,
                duration_days: booking.duration_days,
                total_price: booking.total_price,
                start_date: booking.start_date,
                end_date: booking.end_date,
              }}
              onAction={handleAction}
            />
          ))}
        </div>
      ) : (
        <div className="text-center py-16">
          <div className="text-gray-400 text-6xl mb-4">📦</div>
          <h3 className="text-xl font-semibold text-gray-600 mb-2">
            No {filter !== 'all' ? filter : ''} bookings found
          </h3>
          <p className="text-gray-500">
            {filter === 'pending' 
              ? 'New storage requests will appear here'
              : filter === 'active'
              ? 'Active storage bookings will appear here'
              : filter === 'completed'
              ? 'Completed bookings will appear here'
              : 'Storage requests from farmers will appear here'}
          </p>
        </div>
      )}
    </div>
  );
}
