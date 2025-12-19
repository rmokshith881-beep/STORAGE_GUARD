'use client';

import { Card, CardContent, CardHeader, CardTitle } from "../farmer/ui/card";
import { Badge } from "../farmer/ui/badge";
import { Button } from "../farmer/ui/button";
import { 
  Truck, MapPin, Package, Clock, User, Phone, CheckCircle, XCircle
} from "lucide-react";
import { useState, useEffect } from "react";

interface TransportBooking {
  id: string;
  farmer_id: string;
  farmer_name: string;
  crop_type: string;
  quantity: number;
  pickup_location: string;
  delivery_location: string;
  pickup_lat: number;
  pickup_lon: number;
  delivery_lat: number;
  delivery_lon: number;
  distance_km: number;
  price: number;
  status: string;
  created_at: string;
  vehicle_id?: string;
  vehicle_number?: string;
  driver_name?: string;
  driver_phone?: string;
}

interface VendorVehicle {
  id: string;
  vehicle_number: string;
  vehicle_type: string;
  capacity_quintal: number;
  driver_name: string;
  driver_phone: string;
  status: string;
}

const VendorTransportRequests = () => {
  const [pendingTransports, setPendingTransports] = useState<TransportBooking[]>([]);
  const [myVehicles, setMyVehicles] = useState<VendorVehicle[]>([]);
  const [loading, setLoading] = useState(true);
  const [showAssignModal, setShowAssignModal] = useState(false);
  const [selectedTransport, setSelectedTransport] = useState<TransportBooking | null>(null);
  const [selectedVehicleId, setSelectedVehicleId] = useState<string>('');
  const [vendorId, setVendorId] = useState<string | null>(null);

  const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000';

  // Get user ID and vendor ID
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

  const fetchVendorProfile = async () => {
    const uid = getUserId();
    if (!uid) {
      console.error('❌ No user ID found');
      return;
    }

    try {
      const response = await fetch(`${API_BASE}/storage-guard/vendor-profile?user_id=${uid}`);
      const data = await response.json();
      if (data.success && data.vendor) {
        setVendorId(data.vendor.id);
        console.log('✅ Vendor ID:', data.vendor.id);
      }
    } catch (error) {
      console.error('❌ Error fetching vendor profile:', error);
    }
  };

  // Fetch pending transport requests
  const fetchPendingTransports = async () => {
    if (!vendorId) return;

    try {
      const response = await fetch(`${API_BASE}/storage-guard/transport/pending?vendor_id=${vendorId}`);
      const data = await response.json();
      if (data.success) {
        setPendingTransports(data.transports || []);
        console.log(`✅ Loaded ${data.transports?.length || 0} pending transports`);
      }
    } catch (error) {
      console.error('❌ Error fetching pending transports:', error);
    }
  };

  // Fetch vendor's vehicles
  const fetchMyVehicles = async () => {
    if (!vendorId) return;

    try {
      const response = await fetch(`${API_BASE}/storage-guard/vendor-vehicles?vendor_id=${vendorId}`);
      const data = await response.json();
      if (data.success) {
        setMyVehicles(data.vehicles || []);
        console.log(`✅ Loaded ${data.vehicles?.length || 0} vehicles`);
      }
    } catch (error) {
      console.error('❌ Error fetching vehicles:', error);
    }
  };

  // Assign vehicle to transport
  const handleAssignVehicle = async () => {
    if (!selectedTransport || !selectedVehicleId) return;

    try {
      const response = await fetch(
        `${API_BASE}/storage-guard/transport/${selectedTransport.id}/assign-vehicle`,
        {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ vehicle_id: selectedVehicleId })
        }
      );

      const data = await response.json();
      if (data.success) {
        alert('✅ Vehicle assigned successfully!');
        setShowAssignModal(false);
        setSelectedTransport(null);
        setSelectedVehicleId('');
        fetchPendingTransports();
        fetchMyVehicles();
      } else {
        alert(`❌ Failed to assign vehicle: ${data.error}`);
      }
    } catch (error) {
      console.error('❌ Error assigning vehicle:', error);
      alert('Failed to assign vehicle');
    }
  };

  useEffect(() => {
    fetchVendorProfile();
  }, []);

  useEffect(() => {
    if (vendorId) {
      fetchPendingTransports();
      fetchMyVehicles();
      setLoading(false);
    }
  }, [vendorId]);

  const getStatusBadge = (status: string) => {
    const statusMap: Record<string, { variant: any; label: string; icon: any }> = {
      PENDING: { variant: 'default', label: 'Pending Assignment', icon: Clock },
      CONFIRMED: { variant: 'default', label: 'Assigned', icon: CheckCircle },
      IN_TRANSIT: { variant: 'default', label: 'In Transit', icon: Truck },
      DELIVERED: { variant: 'default', label: 'Delivered', icon: CheckCircle }
    };
    const config = statusMap[status] || statusMap.PENDING;
    const Icon = config.icon;
    return (
      <Badge variant={config.variant} className="flex items-center gap-1">
        <Icon className="w-3 h-3" />
        {config.label}
      </Badge>
    );
  };

  if (loading) {
    return (
      <div className="p-8 text-center">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto"></div>
        <p className="text-gray-600 mt-4">Loading transport requests...</p>
      </div>
    );
  }

  return (
    <div className="p-6">
      {/* Header */}
      <div className="mb-6">
        <h2 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
          <Truck className="w-7 h-7 text-blue-600" />
          Transport Requests
        </h2>
        <p className="text-gray-600 mt-1">Manage transport bookings and assign vehicles</p>
      </div>

      {/* Stats Overview */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Pending Requests</p>
                <p className="text-2xl font-bold text-orange-600">
                  {pendingTransports.filter(t => t.status === 'PENDING').length}
                </p>
              </div>
              <Clock className="w-10 h-10 text-orange-600 opacity-20" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Assigned</p>
                <p className="text-2xl font-bold text-blue-600">
                  {pendingTransports.filter(t => t.status === 'CONFIRMED').length}
                </p>
              </div>
              <CheckCircle className="w-10 h-10 text-blue-600 opacity-20" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">In Transit</p>
                <p className="text-2xl font-bold text-purple-600">
                  {pendingTransports.filter(t => t.status === 'IN_TRANSIT').length}
                </p>
              </div>
              <Truck className="w-10 h-10 text-purple-600 opacity-20" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Available Vehicles</p>
                <p className="text-2xl font-bold text-green-600">
                  {myVehicles.filter(v => v.status === 'AVAILABLE').length}
                </p>
              </div>
              <Truck className="w-10 h-10 text-green-600 opacity-20" />
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Transport Requests Table */}
      <Card>
        <CardHeader>
          <CardTitle>Pending Transport Requests</CardTitle>
        </CardHeader>
        <CardContent>
          {pendingTransports.length === 0 ? (
            <div className="text-center py-12">
              <Truck className="w-16 h-16 text-gray-300 mx-auto mb-4" />
              <p className="text-gray-500">No transport requests at the moment</p>
            </div>
          ) : (
            <div className="space-y-4">
              {pendingTransports.map((transport) => (
                <Card key={transport.id} className="border-l-4 border-l-blue-500">
                  <CardContent className="p-6">
                    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                      {/* Left Column: Route & Crop Info */}
                      <div className="space-y-4">
                        <div className="flex items-start justify-between">
                          <div>
                            <h3 className="font-semibold text-lg text-gray-900">
                              {transport.crop_type} Transport
                            </h3>
                            <p className="text-sm text-gray-600 mt-1">
                              Requested {new Date(transport.created_at).toLocaleDateString()}
                            </p>
                          </div>
                          {getStatusBadge(transport.status)}
                        </div>

                        <div className="space-y-3">
                          <div className="flex items-start gap-3">
                            <MapPin className="w-5 h-5 text-green-600 mt-0.5 flex-shrink-0" />
                            <div>
                              <p className="text-sm font-medium text-gray-700">Pickup</p>
                              <p className="text-sm text-gray-600">{transport.pickup_location}</p>
                            </div>
                          </div>
                          <div className="flex items-start gap-3">
                            <MapPin className="w-5 h-5 text-red-600 mt-0.5 flex-shrink-0" />
                            <div>
                              <p className="text-sm font-medium text-gray-700">Delivery</p>
                              <p className="text-sm text-gray-600">{transport.delivery_location}</p>
                            </div>
                          </div>
                        </div>

                        <div className="flex items-center gap-2 text-sm text-gray-600">
                          <Package className="w-4 h-4" />
                          <span className="font-medium">{transport.quantity} quintals</span>
                          <span className="mx-2">•</span>
                          <span>{transport.distance_km.toFixed(1)} km</span>
                        </div>
                      </div>

                      {/* Right Column: Farmer & Price Info */}
                      <div className="space-y-4">
                        <div className="bg-gray-50 rounded-lg p-4 space-y-3">
                          <div>
                            <p className="text-xs text-gray-500 uppercase tracking-wide">Farmer</p>
                            <p className="text-sm font-medium text-gray-900 mt-1">
                              {transport.farmer_name || 'N/A'}
                            </p>
                          </div>
                          <div>
                            <p className="text-xs text-gray-500 uppercase tracking-wide">Transport Fee</p>
                            <p className="text-2xl font-bold text-green-600 mt-1">
                              ₹{transport.price.toLocaleString()}
                            </p>
                          </div>
                        </div>

                        {transport.status === 'PENDING' ? (
                          <Button
                            onClick={() => {
                              setSelectedTransport(transport);
                              setShowAssignModal(true);
                            }}
                            className="w-full bg-blue-600 hover:bg-blue-700"
                          >
                            <Truck className="w-4 h-4 mr-2" />
                            Assign Vehicle
                          </Button>
                        ) : transport.vehicle_number ? (
                          <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                            <p className="text-xs text-green-700 font-medium mb-2">ASSIGNED VEHICLE</p>
                            <div className="space-y-2 text-sm">
                              <div className="flex items-center gap-2">
                                <Truck className="w-4 h-4 text-green-700" />
                                <span className="font-medium">{transport.vehicle_number}</span>
                              </div>
                              <div className="flex items-center gap-2">
                                <User className="w-4 h-4 text-green-700" />
                                <span>{transport.driver_name}</span>
                              </div>
                              <div className="flex items-center gap-2">
                                <Phone className="w-4 h-4 text-green-700" />
                                <span>{transport.driver_phone}</span>
                              </div>
                            </div>
                          </div>
                        ) : null}
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Assign Vehicle Modal */}
      {showAssignModal && selectedTransport && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-lg shadow-xl max-w-md w-full p-6">
            <h3 className="text-xl font-bold text-gray-900 mb-4">Assign Vehicle</h3>
            
            <div className="mb-4">
              <p className="text-sm text-gray-600 mb-2">
                Transport for <span className="font-medium">{selectedTransport.crop_type}</span>
              </p>
              <p className="text-sm text-gray-600">
                {selectedTransport.quantity} quintals • {selectedTransport.distance_km.toFixed(1)} km
              </p>
            </div>

            <div className="mb-6">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Select Vehicle
              </label>
              <select
                value={selectedVehicleId}
                onChange={(e) => setSelectedVehicleId(e.target.value)}
                className="w-full border border-gray-300 rounded-lg px-3 py-2 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              >
                <option value="">-- Choose Vehicle --</option>
                {myVehicles
                  .filter(v => v.status === 'AVAILABLE')
                  .map((vehicle) => (
                    <option key={vehicle.id} value={vehicle.id}>
                      {vehicle.vehicle_number} - {vehicle.vehicle_type} ({vehicle.capacity_quintal}Q) - {vehicle.driver_name}
                    </option>
                  ))}
              </select>
              {myVehicles.filter(v => v.status === 'AVAILABLE').length === 0 && (
                <p className="text-sm text-orange-600 mt-2">
                  ⚠️ No available vehicles. All vehicles are currently in transit.
                </p>
              )}
            </div>

            <div className="flex gap-3">
              <Button
                onClick={handleAssignVehicle}
                disabled={!selectedVehicleId}
                className="flex-1 bg-blue-600 hover:bg-blue-700 disabled:opacity-50"
              >
                <CheckCircle className="w-4 h-4 mr-2" />
                Assign
              </Button>
              <Button
                onClick={() => {
                  setShowAssignModal(false);
                  setSelectedTransport(null);
                  setSelectedVehicleId('');
                }}
                variant="outline"
                className="flex-1"
              >
                <XCircle className="w-4 h-4 mr-2" />
                Cancel
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default VendorTransportRequests;
