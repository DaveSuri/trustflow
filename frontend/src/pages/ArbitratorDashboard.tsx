import { useEffect, useState } from 'react';
import api from '../services/api';
import type { Dispute } from '../types';

export default function ArbitratorDashboard() {
  const [disputes, setDisputes] = useState<Dispute[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDisputes();
  }, []);

  const fetchDisputes = async () => {
    try {
      const response = await api.get('/arbitrations/queue');
      setDisputes(response.data);
    } catch (error) {
      console.error('Failed to fetch disputes:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="container mx-auto p-4">Loading...</div>;
  }

  return (
    <div className="container mx-auto p-4">
      <h1 className="text-3xl font-bold mb-6">Arbitrator Dashboard</h1>
      
      <div className="grid gap-4">
        {disputes.length === 0 ? (
          <div className="text-center py-12 text-gray-500">
            No disputes in queue
          </div>
        ) : (
          disputes.map((dispute) => (
            <div
              key={dispute.id}
              className="p-4 border rounded-lg hover:shadow-lg transition"
            >
              <div className="flex justify-between items-start">
                <div>
                  <h3 className="text-xl font-semibold">Dispute #{dispute.id}</h3>
                  <p className="text-gray-600">Deal ID: {dispute.deal_id}</p>
                  <p className="text-sm text-gray-500">Reason: {dispute.reason_code}</p>
                  <p className="text-sm text-gray-500">Status: {dispute.status}</p>
                </div>
                <a
                  href={`/disputes/${dispute.id}`}
                  className="bg-indigo-600 text-white px-4 py-2 rounded hover:bg-indigo-700"
                >
                  Review
                </a>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
