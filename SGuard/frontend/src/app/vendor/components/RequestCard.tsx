'use client';

import { FiClock, FiUser, FiPackage, FiCalendar } from 'react-icons/fi';

interface RequestCardProps {
  type: 'product' | 'storage';
  id: string;
  title: string;
  requester: string;
  date: string;
  status: 'pending' | 'approved' | 'rejected' | 'active' | 'confirmed' | 'completed';
  details: Record<string, any>;
  onAction: (action: string, id: string) => void;
}

export default function RequestCard({
  type,
  id,
  title,
  requester,
  date,
  status,
  details,
  onAction
}: RequestCardProps) {
  const getStatusBadge = (status: string) => {
    const colors = {
      pending: 'bg-yellow-100 text-yellow-800',
      confirmed: 'bg-blue-100 text-blue-800',
      approved: 'bg-green-100 text-green-800',
      rejected: 'bg-red-100 text-red-800',
      active: 'bg-blue-500 text-white',
      completed: 'bg-green-500 text-white'
    };
    
    return (
      <span className={`px-3 py-1 rounded-full text-xs font-semibold ${colors[status as keyof typeof colors] || 'bg-gray-100'}`}>
        {status.toUpperCase()}
      </span>
    );
  };

  const formatDate = (dateString: string) => {
    try {
      return new Date(dateString).toLocaleDateString('en-IN', {
        timeZone: 'Asia/Kolkata',
        year: 'numeric',
        month: 'short',
        day: 'numeric'
      });
    } catch {
      return dateString;
    }
  };

  return (
    <div className="bg-white p-5 rounded-lg shadow-sm hover:shadow-md transition-shadow border border-gray-100">
      {/* Header */}
      <div className="flex justify-between items-start mb-4">
        <div className="flex-1">
          <h3 className="font-semibold text-lg text-gray-800 mb-1">{title}</h3>
          <div className="flex items-center text-gray-600 text-sm">
            <FiUser className="mr-1.5" />
            {requester}
          </div>
        </div>
        {getStatusBadge(status)}
      </div>

      {/* Storage Request Details */}
      {type === 'storage' && (
        <div className="space-y-2 mb-4">
          <div className="flex items-center text-sm">
            <FiPackage className="mr-2 text-gray-400" />
            <span className="text-gray-600">Crop:</span>
            <span className="ml-2 font-medium text-gray-800">{details.crop}</span>
          </div>
          <div className="grid grid-cols-2 gap-2 text-sm">
            <div>
              <span className="text-gray-600">Quantity:</span>
              <span className="ml-2 font-medium text-gray-800">{details.quantity_kg} kg</span>
            </div>
            <div>
              <span className="text-gray-600">Duration:</span>
              <span className="ml-2 font-medium text-gray-800">{details.duration_days} days</span>
            </div>
          </div>
          {details.total_price && (
            <div className="text-sm">
              <span className="text-gray-600">Total Price:</span>
              <span className="ml-2 font-semibold text-green-600">₹{Number(details.total_price).toFixed(2)}</span>
            </div>
          )}
          {details.start_date && details.end_date && (
            <div className="text-sm pt-2 border-t border-gray-100">
              <div className="flex items-center text-gray-600">
                <FiCalendar className="mr-1.5" />
                <span>{formatDate(details.start_date)} → {formatDate(details.end_date)}</span>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Product Request Details */}
      {type === 'product' && (
        <div className="mb-4 text-sm">
          <span className="text-gray-600">Quantity:</span>
          <span className="ml-2 font-medium text-gray-800">{details.quantity} units</span>
          {details.notes && (
            <p className="mt-2 text-gray-500 text-xs italic">"{details.notes}"</p>
          )}
        </div>
      )}

      {/* Date */}
      <div className="flex items-center text-gray-500 text-xs mb-4">
        <FiClock className="mr-1.5" />
        Requested on {formatDate(date)}
      </div>

      {/* Action Buttons */}
      <div className="flex space-x-2 pt-3 border-t border-gray-100">
        {status === 'pending' && (
          <>
            <button
              onClick={() => onAction('accept', id)}
              className="flex-1 px-4 py-2 bg-green-500 text-white rounded-md hover:bg-green-600 transition text-sm font-medium"
            >
              Accept
            </button>
            <button
              onClick={() => onAction('reject', id)}
              className="flex-1 px-4 py-2 bg-red-500 text-white rounded-md hover:bg-red-600 transition text-sm font-medium"
            >
              Reject
            </button>
          </>
        )}
        
        {(status === 'active' || status === 'confirmed') && type === 'storage' && (
          <button
            onClick={() => onAction('complete', id)}
            className="flex-1 px-4 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600 transition text-sm font-medium"
          >
            Mark Complete
          </button>
        )}
        
        <button
          onClick={() => onAction('view', id)}
          className="px-4 py-2 bg-gray-100 text-gray-700 rounded-md hover:bg-gray-200 transition text-sm font-medium"
        >
          View Details
        </button>
      </div>
    </div>
  );
}
