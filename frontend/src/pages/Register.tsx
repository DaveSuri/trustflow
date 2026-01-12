import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';
import OTPWidget from '../components/OTPWidget';
import type { UserRole } from '../types';

const MSG91_WIDGET_ID = import.meta.env.VITE_MSG91_WIDGET_ID || '';

export default function Register() {
  const [formData, setFormData] = useState({
    email: '',
    full_name: '',
    role: 'client' as UserRole,
  });
  const [identifier, setIdentifier] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleOTPSuccess = async (data: { token: string }) => {
    setError('');
    setLoading(true);
    try {
      await api.post('/auth/register', {
        access_token: data.token,
        email: formData.email || undefined,
        full_name: formData.full_name || undefined,
        role: formData.role,
      });
      navigate('/deals');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Registration failed');
    } finally {
      setLoading(false);
    }
  };

  const handleOTPFailure = (error: any) => {
    setError('OTP verification failed. Please try again.');
    console.error('OTP failure:', error);
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <div className="max-w-md w-full space-y-8 p-8 bg-white rounded-lg shadow-md">
        <div>
          <h2 className="mt-6 text-center text-3xl font-extrabold text-gray-900">
            Create your account
          </h2>
          <p className="mt-2 text-center text-sm text-gray-600">
            Enter your phone number or email to receive OTP
          </p>
        </div>
        <div className="space-y-4">
          {error && (
            <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
              {error}
            </div>
          )}
          <div>
            <label htmlFor="full_name" className="block text-sm font-medium text-gray-700">
              Full Name (Optional)
            </label>
            <input
              id="full_name"
              name="full_name"
              type="text"
              className="mt-1 appearance-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 rounded-md focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
              value={formData.full_name}
              onChange={(e) => setFormData({ ...formData, full_name: e.target.value })}
            />
          </div>
          <div>
            <label htmlFor="email" className="block text-sm font-medium text-gray-700">
              Email (Optional)
            </label>
            <input
              id="email"
              name="email"
              type="email"
              className="mt-1 appearance-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 rounded-md focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
              value={formData.email}
              onChange={(e) => setFormData({ ...formData, email: e.target.value })}
            />
          </div>
          <div>
            <label htmlFor="identifier" className="block text-sm font-medium text-gray-700">
              Phone Number or Email (Optional)
            </label>
            <input
              id="identifier"
              name="identifier"
              type="text"
              className="mt-1 appearance-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 rounded-md focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
              placeholder="+91XXXXXXXXXX or email@example.com"
              value={identifier}
              onChange={(e) => setIdentifier(e.target.value)}
            />
            <p className="mt-1 text-xs text-gray-500">
              Leave empty to use the phone number from your UPI app
            </p>
          </div>
          <div>
            <label htmlFor="role" className="block text-sm font-medium text-gray-700">
              Role
            </label>
            <select
              id="role"
              name="role"
              className="mt-1 block w-full px-3 py-2 border border-gray-300 bg-white rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
              value={formData.role}
              onChange={(e) => setFormData({ ...formData, role: e.target.value as UserRole })}
            >
              <option value="client">Client</option>
              <option value="provider">Provider</option>
            </select>
          </div>

          {MSG91_WIDGET_ID && (
            <div className="flex justify-center">
              <OTPWidget
                widgetId={MSG91_WIDGET_ID}
                identifier={identifier || undefined}
                onSuccess={handleOTPSuccess}
                onFailure={handleOTPFailure}
              />
            </div>
          )}

          {!MSG91_WIDGET_ID && (
            <div className="bg-yellow-100 border border-yellow-400 text-yellow-700 px-4 py-3 rounded">
              MSG91 Widget ID not configured. Please set VITE_MSG91_WIDGET_ID in .env
            </div>
          )}

          {loading && (
            <div className="text-center text-gray-600">
              Verifying OTP and creating account...
            </div>
          )}
        </div>

        <div className="text-center">
          <a href="/login" className="font-medium text-indigo-600 hover:text-indigo-500">
            Already have an account? Sign in
          </a>
        </div>
      </div>
    </div>
  );
}
