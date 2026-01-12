import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import api from '../services/api';
import type { Deal, Milestone } from '../types';

export default function DealDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [deal, setDeal] = useState<Deal | null>(null);
  const [milestones, setMilestones] = useState<Milestone[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (id) {
      fetchDeal();
      fetchMilestones();
    }
  }, [id]);

  const fetchDeal = async () => {
    try {
      const response = await api.get(`/deals/${id}`);
      setDeal(response.data);
    } catch (error) {
      console.error('Failed to fetch deal:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchMilestones = async () => {
    try {
      const response = await api.get(`/deals/${id}/milestones`);
      setMilestones(response.data);
    } catch (error) {
      console.error('Failed to fetch milestones:', error);
    }
  };

  const handleAccept = async () => {
    try {
      await api.post(`/deals/${id}/accept`);
      fetchDeal();
    } catch (error) {
      console.error('Failed to accept deal:', error);
    }
  };

  const handleFund = async () => {
    try {
      await api.post(`/deals/${id}/fund`);
      fetchDeal();
    } catch (error) {
      console.error('Failed to fund deal:', error);
    }
  };

  if (loading) {
    return <div className="container mx-auto p-4">Loading...</div>;
  }

  if (!deal) {
    return <div className="container mx-auto p-4">Deal not found</div>;
  }

  return (
    <div className="container mx-auto p-4 max-w-4xl">
      <div className="flex justify-between items-start mb-6">
        <div>
          <h1 className="text-3xl font-bold">Deal #{deal.id}</h1>
          <p className="text-gray-600 mt-2">Status: {deal.status}</p>
        </div>
        <button
          onClick={() => navigate('/deals')}
          className="bg-gray-600 text-white px-4 py-2 rounded hover:bg-gray-700"
        >
          Back
        </button>
      </div>

      <div className="bg-white p-6 rounded-lg shadow mb-6">
        <h2 className="text-xl font-semibold mb-4">Deal Information</h2>
        <div className="grid grid-cols-2 gap-4">
          <div>
            <p className="text-sm text-gray-600">Total Amount</p>
            <p className="text-lg font-semibold">₹{deal.total_amount}</p>
          </div>
          <div>
            <p className="text-sm text-gray-600">Auto-approval Window</p>
            <p className="text-lg">{deal.auto_approval_hours} hours</p>
          </div>
        </div>
        {deal.terms && (
          <div className="mt-4">
            <p className="text-sm text-gray-600 mb-2">Terms & Conditions</p>
            <p className="text-gray-800">{deal.terms}</p>
          </div>
        )}
      </div>

      <div className="bg-white p-6 rounded-lg shadow mb-6">
        <h2 className="text-xl font-semibold mb-4">Actions</h2>
        <div className="flex gap-4">
          {deal.status === 'pending_acceptance' && (
            <button
              onClick={handleAccept}
              className="bg-indigo-600 text-white px-4 py-2 rounded hover:bg-indigo-700"
            >
              Accept Deal
            </button>
          )}
          {deal.status === 'accepted' && (
            <button
              onClick={handleFund}
              className="bg-green-600 text-white px-4 py-2 rounded hover:bg-green-700"
            >
              Fund Deal
            </button>
          )}
        </div>
      </div>

      <div className="bg-white p-6 rounded-lg shadow">
        <h2 className="text-xl font-semibold mb-4">Milestones</h2>
        {milestones.length === 0 ? (
          <p className="text-gray-500">No milestones yet</p>
        ) : (
          <div className="space-y-4">
            {milestones.map((milestone) => (
              <div key={milestone.id} className="border rounded-lg p-4">
                <div className="flex justify-between items-start mb-2">
                  <div>
                    <h3 className="font-semibold">Milestone #{milestone.sequence}</h3>
                    <p className="text-gray-600">₹{milestone.amount}</p>
                  </div>
                  <span className={`px-3 py-1 rounded text-sm ${
                    milestone.status === 'approved' ? 'bg-green-100 text-green-800' :
                    milestone.status === 'submitted' ? 'bg-blue-100 text-blue-800' :
                    'bg-gray-100 text-gray-800'
                  }`}>
                    {milestone.status}
                  </span>
                </div>
                <p className="text-gray-700">{milestone.description}</p>
                {milestone.deadline && (
                  <p className="text-sm text-gray-500 mt-2">
                    Deadline: {new Date(milestone.deadline).toLocaleString()}
                  </p>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
