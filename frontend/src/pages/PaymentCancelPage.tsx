import React from 'react';
import { Link } from 'react-router-dom';

const PaymentCancelPage: React.FC = () => {
  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <div className="max-w-2xl w-full mx-4">
        <div className="card text-center">
          {/* Cancel Icon */}
          <div className="text-6xl mb-6">😔</div>

          {/* Cancel Message */}
          <h1 className="text-3xl font-bold mb-4">Payment Cancelled</h1>
          <p className="text-xl text-gray-600 mb-8">
            Your subscription upgrade was cancelled
          </p>

          {/* Message */}
          <div className="bg-gray-50 rounded-lg p-6 mb-8">
            <p className="text-gray-700">
              No worries! You can still use our free plan with 2 conversions per day.
              Upgrade to PRO anytime to unlock unlimited conversions and premium features.
            </p>
          </div>

          {/* What You're Missing */}
          <div className="bg-gradient-to-r from-primary-50 to-purple-50 rounded-lg p-6 mb-8 text-left">
            <h3 className="font-semibold text-lg mb-4 text-center">
              What you're missing with PRO:
            </h3>
            <div className="space-y-3">
              <div className="flex items-center space-x-3">
                <span className="text-2xl">🚀</span>
                <div>
                  <div className="font-medium">Unlimited Conversions</div>
                  <div className="text-sm text-gray-600">
                    Convert as many files as you need, no daily limits
                  </div>
                </div>
              </div>
              <div className="flex items-center space-x-3">
                <span className="text-2xl">⚡</span>
                <div>
                  <div className="font-medium">5x Faster Processing</div>
                  <div className="text-sm text-gray-600">
                    Priority queue means your files are processed instantly
                  </div>
                </div>
              </div>
              <div className="flex items-center space-x-3">
                <span className="text-2xl">🚫</span>
                <div>
                  <div className="font-medium">Ad-Free Experience</div>
                  <div className="text-sm text-gray-600">
                    Focus on your work without any distractions
                  </div>
                </div>
              </div>
              <div className="flex items-center space-x-3">
                <span className="text-2xl">📦</span>
                <div>
                  <div className="font-medium">Batch Processing</div>
                  <div className="text-sm text-gray-600">
                    Convert up to 20 files at once
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* CTAs */}
          <div className="space-y-4">
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link to="/pricing" className="btn-primary">
                View Pricing Again
              </Link>
              <Link to="/" className="btn-secondary">
                Continue with Free Plan
              </Link>
            </div>
          </div>

          {/* Special Offer */}
          <div className="mt-8 p-4 bg-yellow-50 rounded-lg border border-yellow-200">
            <p className="text-sm font-medium text-yellow-800">
              💰 <strong>Limited Time:</strong> Get 20% off your first month with code{' '}
              <span className="font-mono bg-yellow-200 px-2 py-1 rounded">WELCOME20</span>
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PaymentCancelPage;
