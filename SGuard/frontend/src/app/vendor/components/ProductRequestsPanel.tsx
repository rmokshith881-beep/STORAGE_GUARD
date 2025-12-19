'use client';

import { useState, useEffect } from 'react';
import RequestCard from './RequestCard';

interface ProductRequest {
  id: string;
  productId: number;
  productName: string;
  requesterName: string;
  requesterType: 'Farmer' | 'Landowner' | 'Other';
  quantity: number;
  status: 'pending' | 'approved' | 'rejected';
  date: string;
  notes?: string;
}

export default function ProductRequestsPanel() {
  const [requests, setRequests] = useState<ProductRequest[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Fetch product requests (mock data for now - replace with real API)
    const fetchRequests = async () => {
      try {
        // TODO: Replace with real API call
        const mockRequests: ProductRequest[] = [
          {
            id: 'REQ-1001',
            productId: 1,
            productName: 'Soil Moisture Sensor',
            requesterName: 'John Farmer',
            requesterType: 'Farmer',
            quantity: 2,
            status: 'pending',
            date: '2024-12-05',
            notes: 'Need for my wheat field'
          },
          {
            id: 'REQ-1002',
            productId: 2,
            productName: 'Agricultural Drone X200',
            requesterName: 'Smith Farms',
            requesterType: 'Landowner',
            quantity: 1,
            status: 'approved',
            date: '2024-12-04',
            notes: 'For crop monitoring across 100 acres'
          },
          {
            id: 'REQ-1003',
            productId: 3,
            productName: 'Automatic Harvester',
            requesterName: 'Green Valley Co-op',
            requesterType: 'Other',
            quantity: 1,
            status: 'rejected',
            date: '2024-12-03',
            notes: 'Out of stock at the moment'
          },
        ];
        
        setRequests(mockRequests);
        setLoading(false);
      } catch (error) {
        console.error('Error fetching requests:', error);
        setLoading(false);
      }
    };

    fetchRequests();
  }, []);

  const handleAction = (action: string, id: string) => {
    if (action === 'accept') {
      setRequests(prev => 
        prev.map(req =>
          req.id === id ? { ...req, status: 'approved' as const } : req
        )
      );
      // TODO: Call API to update status
    } else if (action === 'reject') {
      setRequests(prev =>
        prev.map(req =>
          req.id === id ? { ...req, status: 'rejected' as const } : req
        )
      );
      // TODO: Call API to update status
    } else if (action === 'view') {
      const request = requests.find(r => r.id === id);
      if (request) {
        alert(`Product Request Details:\n\nID: ${request.id}\nProduct: ${request.productName}\nRequester: ${request.requesterName}\nQuantity: ${request.quantity}\nStatus: ${request.status}`);
      }
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center py-16">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
        <span className="ml-3 text-gray-600">Loading product requests...</span>
      </div>
    );
  }

  return (
    <div>
      <h2 className="text-2xl font-bold mb-6 text-gray-800">Product Requests</h2>
      
      {requests.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {requests.map(request => (
            <RequestCard
              key={request.id}
              type="product"
              id={request.id}
              title={request.productName}
              requester={`${request.requesterName} (${request.requesterType})`}
              date={request.date}
              status={request.status}
              details={{
                quantity: request.quantity,
                notes: request.notes,
              }}
              onAction={handleAction}
            />
          ))}
        </div>
      ) : (
        <div className="text-center py-16">
          <div className="text-gray-400 text-6xl mb-4">📦</div>
          <h3 className="text-xl font-semibold text-gray-600 mb-2">
            No product requests found
          </h3>
          <p className="text-gray-500">
            Product requests from farmers will appear here
          </p>
        </div>
      )}
    </div>
  );
}
