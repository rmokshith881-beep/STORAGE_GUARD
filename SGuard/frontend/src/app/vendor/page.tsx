'use client';

import { useState, useEffect } from 'react';
import { FiHome, FiShoppingBag, FiUsers, FiTruck, FiCreditCard, FiBarChart2, FiInbox } from 'react-icons/fi';
import Topbar from '@/app/admin/components/Topbar';
import ProtectedRoute from '@/app/admin/components/ProtectedRoute';
import { clearAuth, getUser } from '@/lib/auth';
import { Toaster } from 'react-hot-toast';

// Import all dashboard components
import Dashboard from './dashboard';
import Products from './Products';
import Customers from './customers';
import Orders from './orders';
import Payments from './payments';
import PerformanceAnalysis from './performanceanalysis';
import Requests from './requests';

type ActiveView = 'dashboard' | 'products' | 'customers' | 'orders' | 'payments' | 'performance' | 'requests';

export default function DashboardPage() {
  const [activeView, setActiveView] = useState<ActiveView>('dashboard');
  const [pendingCount, setPendingCount] = useState<number>(0);

  // Fetch pending storage requests count
  useEffect(() => {
    const fetchPendingCount = async () => {
      try {
        const user = getUser();
        if (!user || !user.id) return;
        
        const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000';
        
        // Fetch vendor profile to get vendor_id
        const profileRes = await fetch(`${API_BASE}/storage-guard/vendor-profile?user_id=${user.id}`, {
          headers: { 'Content-Type': 'application/json' }
        });

        if (!profileRes.ok) return;
        const vendorProfile = await profileRes.json();

        // Fetch vendor bookings
        const bookingsRes = await fetch(
          `${API_BASE}/storage-guard/vendor-bookings?vendor_id=${vendorProfile.vendor?.id || vendorProfile.id}`,
          { headers: { 'Content-Type': 'application/json' } }
        );

        if (bookingsRes.ok) {
          const bookings = await bookingsRes.json();
          const pending = bookings.bookings?.filter((b: any) => b.booking_status === 'PENDING' || b.booking_status === 'pending').length || 0;
          setPendingCount(pending);
        }
      } catch (error) {
        console.error('Error fetching pending count:', error);
      }
    };

    fetchPendingCount();
    
    // Refresh count every 30 seconds
    const interval = setInterval(fetchPendingCount, 30000);
    return () => clearInterval(interval);
  }, []);

  const handleNavigation = (view: ActiveView) => {
    setActiveView(view);
  };

  // Mock notifications data for Topbar
  const notifications = [
    { id: '1', message: 'New order #1234 has been placed', time: '2 min ago', userType: 'Vendor', type: 'order', read: false },
    { id: '2', message: 'Payment received from John Doe', time: '1 hour ago', userType: 'Vendor', type: 'payment', read: false },
    { id: '3', message: 'Your product has been approved', time: '5 hours ago', userType: 'Vendor', type: 'approval', read: true },
  ];

  const handleLogout = () => {
    // Handle logout logic for Vendor with tab isolation
    console.log('Vendor logout');
    
    // Clear authentication data with tab isolation
    clearAuth();
    
    // Redirect to login page or home
    window.location.href = '/';
  };

  // Render the active component based on the current view
  const renderActiveView = () => {
    switch (activeView) {
      case 'dashboard':
        return <Dashboard />;
      case 'products':
        return <Products />;
      case 'customers':
        return <Customers />;
      case 'orders':
        return <Orders />;
      case 'payments':
        return <Payments />;
      case 'performance':
        return <PerformanceAnalysis />;
      case 'requests':
        return <Requests />;
      default:
        return <Dashboard />;
    }
  };

  return (
    <ProtectedRoute requiredRole="vendor">
    <div className="flex h-screen bg-gray-100">
      {/* Sidebar */}
      <div className="w-64 bg-white shadow-md">
        <div className="p-4 border-b">
          <div className="flex items-center">
            <img 
              src="/images.png" 
              alt="Agrihub Logo" 
              className="w-8 h-8 mr-2 rounded-md"
            />
            <h1 className="text-xl font-semibold">Agrihub</h1>
          </div>
          {/* <div className="text-blue-600 text-sm ml-10">అగ్రిహబ్</div> */}
        </div>
        <nav className="mt-4">
          {[
            { id: 'dashboard', label: 'Dashboard', telugu: 'డాష్‌బోర్డ్', icon: <FiHome className="w-5 h-5" /> },
            { id: 'requests', label: 'Requests', telugu: 'అభ్యర్థనలు', icon: <FiInbox className="w-5 h-5" /> },
            { id: 'products', label: 'Products', telugu: 'ఉత్పత్తులు', icon: <FiShoppingBag className="w-5 h-5" /> },
            { id: 'customers', label: 'Customers', telugu: 'కస్టమర్లు', icon: <FiUsers className="w-5 h-5" /> },
            { id: 'payments', label: 'Payments', telugu: 'చెల్లింపులు', icon: <FiCreditCard className="w-5 h-5" /> },
            { id: 'orders', label: 'Orders Tracking', telugu: 'ఆర్డర్ల ట్రాకింగ్', icon: <FiTruck className="w-5 h-5" /> },
            { id: 'performance', label: 'Performance', telugu: 'పనితీరు', icon: <FiBarChart2 className="w-5 h-5" /> },
          ].map((item) => (
            <button
              key={item.id}
              onClick={() => handleNavigation(item.id as ActiveView)}
              className={`flex items-center w-full px-4 py-3 text-left ${
                activeView === item.id
                  ? 'bg-green-50 text-green-600 border-r-4 border-green-600'
                  : 'text-gray-700 hover:bg-gray-100 hover:text-green-600'
              }`}
            >
              <span className="mr-3">{item.icon}</span>
              <span className="flex flex-col flex-1">
                <span>{item.label}</span>
                <span className="text-blue-600 text-xs">{item.telugu}</span>
              </span>
              {item.id === 'requests' && pendingCount > 0 && (
                <span className="ml-auto bg-red-500 text-white text-xs font-bold rounded-full px-2 py-0.5 min-w-[20px] text-center">
                  {pendingCount}
                </span>
              )}
            </button>
          ))}
        </nav>
      </div>

      {/* Main Content */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Global Topbar */}
        <Topbar
          userName="Vendor User"
          userEmail="vendor@agrihub.com"
          userType="Vendor"
          notifications={notifications}
          onLogout={handleLogout}
        />
        
        {/* Page Title */}
        <div className="bg-white border-b px-6 py-4">
          <h1 className="text-xl font-semibold text-gray-800 capitalize">
            {activeView}
          </h1>
        </div>

        {/* Page Content */}
        <main className="flex-1 overflow-y-auto p-6 bg-gray-50">
          {renderActiveView()}
        </main>
      </div>
      
      {/* Toast Notifications */}
      <Toaster 
        position="top-right"
        toastOptions={{
          duration: 4000,
          style: {
            background: '#363636',
            color: '#fff',
          },
          success: {
            duration: 3000,
            iconTheme: {
              primary: '#22c55e',
              secondary: '#fff',
            },
          },
          error: {
            duration: 4000,
            iconTheme: {
              primary: '#ef4444',
              secondary: '#fff',
            },
          },
        }}
      />
    </div>
    </ProtectedRoute>
  );
}