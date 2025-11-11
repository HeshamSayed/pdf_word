import React, { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAppDispatch, useAppSelector } from '../hooks/useRedux';
import { fetchSubscriptionPlans, startTrial } from '../store/slices/subscriptionSlice';
import { toast } from 'react-toastify';
import api from '../services/api';

const PricingPage: React.FC = () => {
  const navigate = useNavigate();
  const dispatch = useAppDispatch();
  const { plans, loading } = useAppSelector((state) => state.subscription);
  const { user, isAuthenticated } = useAppSelector((state) => state.auth);

  useEffect(() => {
    dispatch(fetchSubscriptionPlans());
  }, [dispatch]);

  const handleStartTrial = async () => {
    if (!isAuthenticated) {
      navigate('/register');
      return;
    }

    try {
      await dispatch(startTrial()).unwrap();
      toast.success('Trial started! Enjoy 7 days of PRO features');
      navigate('/dashboard');
    } catch (error: any) {
      toast.error(error.error || 'Failed to start trial');
    }
  };

  const handleSubscribe = async () => {
    if (!isAuthenticated) {
      navigate('/register');
      return;
    }

    try {
      const response = await api.createCheckoutSession({
        success_url: `${window.location.origin}/dashboard`,
        cancel_url: `${window.location.origin}/pricing`,
      });

      window.location.href = response.data.checkout_url;
    } catch (error) {
      toast.error('Failed to create checkout session');
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 py-16">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="text-center mb-16">
          <h1 className="text-4xl font-bold mb-4">Simple, Transparent Pricing</h1>
          <p className="text-xl text-gray-600">
            Choose the plan that's right for you
          </p>
        </div>

        {/* Pricing Cards */}
        <div className="grid md:grid-cols-2 gap-8 max-w-5xl mx-auto">
          {/* FREE Plan */}
          <div className="card">
            <h3 className="text-2xl font-bold mb-4">Free</h3>
            <div className="mb-6">
              <span className="text-4xl font-bold">$0</span>
              <span className="text-gray-600">/month</span>
            </div>

            <ul className="space-y-3 mb-8">
              <li className="flex items-center">
                <span className="text-green-500 mr-2">✓</span>
                2 conversions per day
              </li>
              <li className="flex items-center">
                <span className="text-green-500 mr-2">✓</span>
                10MB max file size
              </li>
              <li className="flex items-center">
                <span className="text-green-500 mr-2">✓</span>
                All PDF tools
              </li>
              <li className="flex items-center">
                <span className="text-green-500 mr-2">✓</span>
                Standard processing speed
              </li>
              <li className="flex items-center text-gray-400">
                <span className="mr-2">✗</span>
                Ads displayed
              </li>
            </ul>

            <button className="btn-secondary w-full" disabled>
              Current Plan
            </button>
          </div>

          {/* PRO Plan */}
          <div className="card border-4 border-primary-500 relative">
            <div className="absolute -top-4 left-1/2 transform -translate-x-1/2 bg-primary-500 text-white px-4 py-1 rounded-full text-sm font-semibold">
              POPULAR
            </div>

            <h3 className="text-2xl font-bold mb-4">PRO</h3>
            <div className="mb-6">
              <span className="text-4xl font-bold">$9.99</span>
              <span className="text-gray-600">/month</span>
            </div>

            <ul className="space-y-3 mb-8">
              <li className="flex items-center">
                <span className="text-green-500 mr-2">✓</span>
                <strong>Unlimited</strong> conversions
              </li>
              <li className="flex items-center">
                <span className="text-green-500 mr-2">✓</span>
                100MB max file size
              </li>
              <li className="flex items-center">
                <span className="text-green-500 mr-2">✓</span>
                <strong>5x faster</strong> processing
              </li>
              <li className="flex items-center">
                <span className="text-green-500 mr-2">✓</span>
                <strong>Zero</strong> advertisements
              </li>
              <li className="flex items-center">
                <span className="text-green-500 mr-2">✓</span>
                Batch processing (20 files)
              </li>
              <li className="flex items-center">
                <span className="text-green-500 mr-2">✓</span>
                Priority support
              </li>
              <li className="flex items-center">
                <span className="text-green-500 mr-2">✓</span>
                API access (1000 calls/month)
              </li>
            </ul>

            {user?.is_pro ? (
              <button className="btn-primary w-full" disabled>
                Current Plan
              </button>
            ) : user?.has_trialed ? (
              <button onClick={handleSubscribe} className="btn-primary w-full">
                Subscribe Now
              </button>
            ) : (
              <button onClick={handleStartTrial} className="btn-primary w-full">
                Start 7-Day Free Trial
              </button>
            )}

            <p className="text-center text-sm text-gray-600 mt-4">
              No credit card required for trial
            </p>
          </div>
        </div>

        {/* Comparison Table */}
        <div className="mt-16 max-w-5xl mx-auto">
          <h2 className="text-2xl font-bold text-center mb-8">Compare Features</h2>

          <div className="bg-white rounded-xl shadow-lg overflow-hidden">
            <table className="w-full">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-4 text-left">Feature</th>
                  <th className="px-6 py-4 text-center">Free</th>
                  <th className="px-6 py-4 text-center bg-primary-50">PRO</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-200">
                <tr>
                  <td className="px-6 py-4">Daily conversions</td>
                  <td className="px-6 py-4 text-center">2</td>
                  <td className="px-6 py-4 text-center bg-primary-50">Unlimited</td>
                </tr>
                <tr>
                  <td className="px-6 py-4">Max file size</td>
                  <td className="px-6 py-4 text-center">10MB</td>
                  <td className="px-6 py-4 text-center bg-primary-50">100MB</td>
                </tr>
                <tr>
                  <td className="px-6 py-4">Processing speed</td>
                  <td className="px-6 py-4 text-center">Standard</td>
                  <td className="px-6 py-4 text-center bg-primary-50">5x Faster</td>
                </tr>
                <tr>
                  <td className="px-6 py-4">Advertisements</td>
                  <td className="px-6 py-4 text-center">Yes</td>
                  <td className="px-6 py-4 text-center bg-primary-50">No</td>
                </tr>
                <tr>
                  <td className="px-6 py-4">Batch processing</td>
                  <td className="px-6 py-4 text-center">No</td>
                  <td className="px-6 py-4 text-center bg-primary-50">Up to 20 files</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        {/* FAQ */}
        <div className="mt-16 max-w-3xl mx-auto">
          <h2 className="text-2xl font-bold text-center mb-8">Frequently Asked Questions</h2>

          <div className="space-y-6">
            <div className="card">
              <h3 className="font-semibold mb-2">Can I cancel anytime?</h3>
              <p className="text-gray-600">
                Yes! Cancel your subscription anytime from your dashboard. You'll retain PRO features until the end of your billing period.
              </p>
            </div>

            <div className="card">
              <h3 className="font-semibold mb-2">What payment methods do you accept?</h3>
              <p className="text-gray-600">
                We accept all major credit cards through Stripe, our secure payment processor.
              </p>
            </div>

            <div className="card">
              <h3 className="font-semibold mb-2">Is the free trial really free?</h3>
              <p className="text-gray-600">
                Yes! No credit card required. You get full PRO features for 7 days. After the trial, you'll return to the free plan unless you subscribe.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PricingPage;
