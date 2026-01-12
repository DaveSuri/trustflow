import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import OTPWidget from '../components/OTPWidget';

const MSG91_WIDGET_ID = import.meta.env.VITE_MSG91_WIDGET_ID || '';

export default function Login() {
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [identifier, setIdentifier] = useState('');
  const [otpToken, setOtpToken] = useState<string | null>(null);
  const { login } = useAuthStore();
  const navigate = useNavigate();

  const handleOTPSuccess = async (data: { token: string }) => {
    setOtpToken(data.token);
    setError('');
    setLoading(true);
    
    try {
      await login(data.token);
      navigate('/deals');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Login failed');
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
            Sign in to TrustFlow
          </h2>
          <p className="mt-2 text-center text-sm text-gray-600">
            Enter your phone number or email to receive OTP
          </p>
        </div>

        {error && (
          <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
            {error}
          </div>
        )}

        <div className="space-y-4">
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
              Verifying OTP...
            </div>
          )}
        </div>

        <div className="text-center">
          <a href="/register" className="font-medium text-indigo-600 hover:text-indigo-500">
            Don't have an account? Sign up
          </a>
        </div>
      </div>
    </div>
  );
}
