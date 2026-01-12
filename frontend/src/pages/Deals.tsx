import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../services/api';
import type { Deal } from '../types';
import { useAuthStore } from '../store/authStore';

export default function Deals() {
  const [deals, setDeals] = useState<Deal[]>([]);
  const [loading, setLoading] = useState(true);
  const { user, logout } = useAuthStore();

  useEffect(() => {
    fetchDeals();
  }, []);

  const fetchDeals = async () => {
    try {
      const response = await api.get('/deals');
      setDeals(response.data);
    } catch (error) {
      console.error('Failed to fetch deals:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="container mx-auto p-4">Loading...</div>;
  }

  return (
    <div className="container mx-auto p-4">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold">Deals</h1>
        <div className="flex gap-4">
          {user?.role === 'client' && (
            <Link
              to="/deals/create"
              className="bg-indigo-600 text-white px-4 py-2 rounded hover:bg-indigo-700"
            >
              Create Deal
            </Link>
          )}
          <button
            onClick={logout}
            className="bg-gray-600 text-white px-4 py-2 rounded hover:bg-gray-700"
          >
            Logout
          </button>
        </div>
      </div>

      <div className="grid gap-4">
        {deals.length === 0 ? (
          <div className="text-center py-12 text-gray-500">
            No deals found. {user?.role === 'client' && 'Create your first deal!'}
          </div>
        ) : (
          deals.map((deal) => (
            <Link
              key={deal.id}
              to={`/deals/${deal.id}`}
              className="block p-4 border rounded-lg hover:shadow-lg transition"
            >
              <div className="flex justify-between items-start">
                <div>
                  <h3 className="text-xl font-semibold">Deal #{deal.id}</h3>
                  <p className="text-gray-600">Amount: ₹{deal.total_amount}</p>
                  <p className="text-sm text-gray-500">Status: {deal.status}</p>
                </div>
                <span className={`px-3 py-1 rounded text-sm ${
                  deal.status === 'completed' ? 'bg-green-100 text-green-800' :
                  deal.status === 'disputed' ? 'bg-red-100 text-red-800' :
                  'bg-blue-100 text-blue-800'
                }`}>
                  {deal.status}
                </span>
              </div>
            </Link>
          ))
        )}
      </div>
    </div>
  );
}
