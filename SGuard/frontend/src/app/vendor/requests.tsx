'use client';

import { useState } from 'react';
import { FiBox, FiArchive, FiTruck } from 'react-icons/fi';
import ProductRequestsPanel from './components/ProductRequestsPanel';
import VendorStorageGuard from './VendorStorageGuard';
import VendorTransportRequests from './VendorTransportRequests';

type RequestTab = 'products' | 'storage' | 'transport';

export default function Requests() {
  const [activeTab, setActiveTab] = useState<RequestTab>('storage'); // Default to storage

  return (
    <div className="bg-gray-50 min-h-screen">
      {/* Tab Navigation */}
      <div className="flex space-x-4 border-b border-gray-200 bg-white px-4">
        <button
          onClick={() => setActiveTab('storage')}
          className={`px-6 py-4 flex items-center transition-all font-medium ${
            activeTab === 'storage'
              ? 'border-b-3 border-blue-500 text-blue-600'
              : 'text-gray-500 hover:text-gray-700 hover:border-b-2 hover:border-gray-300'
          }`}
        >
          <FiArchive className="mr-2 text-lg" />
          <span>Storage Guard</span>
        </button>
        <button
          onClick={() => setActiveTab('transport')}
          className={`px-6 py-4 flex items-center transition-all font-medium ${
            activeTab === 'transport'
              ? 'border-b-3 border-blue-500 text-blue-600'
              : 'text-gray-500 hover:text-gray-700 hover:border-b-2 hover:border-gray-300'
          }`}
        >
          <FiTruck className="mr-2 text-lg" />
          <span>Transport Requests</span>
        </button>
        <button
          onClick={() => setActiveTab('products')}
          className={`px-6 py-4 flex items-center transition-all font-medium ${
            activeTab === 'products'
              ? 'border-b-3 border-blue-500 text-blue-600'
              : 'text-gray-500 hover:text-gray-700 hover:border-b-2 hover:border-gray-300'
          }`}
        >
          <FiBox className="mr-2 text-lg" />
          <span>Product Requests</span>
        </button>
      </div>

      {/* Tab Content */}
      <div>
        {activeTab === 'storage' && <VendorStorageGuard />}
        {activeTab === 'transport' && <VendorTransportRequests />}
        {activeTab === 'products' && <ProductRequestsPanel />}
      </div>
    </div>
  );
}