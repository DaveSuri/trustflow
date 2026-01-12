import { useEffect, useState } from 'react';
import api from '../services/api';

export default function AdminDashboard() {
  const [stats, setStats] = useState({
    total_deals: 0,
    active_disputes: 0,
    total_payments: 0,
    total_amount: 0,
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const response = await api.get('/admin/analytics');
      setStats(response.data);
    } catch (error) {
      console.error('Failed to fetch stats:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="container mx-auto p-4">Loading...</div>;
  }

  return (
    <div className="container mx-auto p-4">
      <h1 className="text-3xl font-bold mb-6">Admin Dashboard</h1>
      
      <div className="grid grid-cols-4 gap-4 mb-8">
        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-sm text-gray-600">Total Deals</h3>
          <p className="text-2xl font-bold">{stats.total_deals}</p>
        </div>
        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-sm text-gray-600">Active Disputes</h3>
          <p className="text-2xl font-bold">{stats.active_disputes}</p>
        </div>
        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-sm text-gray-600">Total Payments</h3>
          <p className="text-2xl font-bold">{stats.total_payments}</p>
        </div>
        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-sm text-gray-600">Total Amount</h3>
          <p className="text-2xl font-bold">₹{stats.total_amount}</p>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div className="bg-white p-6 rounded-lg shadow">
          <h2 className="text-xl font-semibold mb-4">Quick Actions</h2>
          <div className="space-y-2">
            <a href="/admin/deals" className="block text-indigo-600 hover:underline">
              View All Deals
            </a>
            <a href="/admin/disputes" className="block text-indigo-600 hover:underline">
              View Dispute Queue
            </a>
            <a href="/admin/payments" className="block text-indigo-600 hover:underline">
              Payment Reconciliation
            </a>
          </div>
        </div>
      </div>
    </div>
  );
}
