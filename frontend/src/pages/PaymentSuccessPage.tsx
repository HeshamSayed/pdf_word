import React, { useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAppDispatch } from '../hooks/useRedux';
import { checkAuth } from '../store/slices/authSlice';

const PaymentSuccessPage: React.FC = () => {
  const dispatch = useAppDispatch();

  useEffect(() => {
    // Refresh user data to get updated subscription status
    dispatch(checkAuth());
  }, [dispatch]);

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <div className="max-w-2xl w-full mx-4">
        <div className="card text-center">
          {/* Success Icon */}
          <div className="text-6xl mb-6">🎉</div>

          {/* Success Message */}
          <h1 className="text-3xl font-bold mb-4">Welcome to PRO!</h1>
          <p className="text-xl text-gray-600 mb-8">
            Your subscription has been activated successfully
          </p>

          {/* Benefits Summary */}
          <div className="bg-gradient-to-r from-primary-50 to-purple-50 rounded-lg p-6 mb-8">
            <h3 className="font-semibold text-lg mb-4">Your PRO Benefits:</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-left">
              <div className="flex items-center space-x-2">
                <span className="text-2xl">✅</span>
                <span>Unlimited conversions</span>
              </div>
              <div className="flex items-center space-x-2">
                <span className="text-2xl">⚡</span>
                <span>5x faster processing</span>
              </div>
              <div className="flex items-center space-x-2">
                <span className="text-2xl">🚫</span>
                <span>Zero advertisements</span>
              </div>
              <div className="flex items-center space-x-2">
                <span className="text-2xl">📦</span>
                <span>Batch processing</span>
              </div>
              <div className="flex items-center space-x-2">
                <span className="text-2xl">💯</span>
                <span>100MB file size limit</span>
              </div>
              <div className="flex items-center space-x-2">
                <span className="text-2xl">🔑</span>
                <span>API access</span>
              </div>
            </div>
          </div>

          {/* Next Steps */}
          <div className="space-y-4">
            <p className="text-gray-600 mb-6">
              Ready to supercharge your productivity?
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link to="/dashboard" className="btn-primary">
                Go to Dashboard
              </Link>
              <Link to="/" className="btn-secondary">
                Start Converting
              </Link>
            </div>
          </div>

          {/* Additional Info */}
          <div className="mt-8 pt-8 border-t border-gray-200 text-sm text-gray-600">
            <p>A receipt has been sent to your email address.</p>
            <p className="mt-2">
              Manage your subscription anytime in{' '}
              <Link to="/settings" className="text-primary-600 hover:underline">
                Settings
              </Link>
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PaymentSuccessPage;
