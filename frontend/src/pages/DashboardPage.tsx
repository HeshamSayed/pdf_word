import React, { useEffect, useState } from 'react';
import { useAppSelector } from '../hooks/useRedux';
import { Link } from 'react-router-dom';
import api from '../services/api';
import { UserAnalytics } from '../types';

const DashboardPage: React.FC = () => {
  const { user } = useAppSelector((state) => state.auth);
  const [analytics, setAnalytics] = useState<UserAnalytics | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchAnalytics = async () => {
      try {
        const response = await api.getUserAnalytics();
        setAnalytics(response.data);
      } catch (error) {
        console.error('Failed to fetch analytics');
      } finally {
        setLoading(false);
      }
    };

    fetchAnalytics();
  }, []);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 py-12">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2">Dashboard</h1>
          <p className="text-gray-600">Welcome back, {user?.username}!</p>
        </div>

        {/* Subscription Status */}
        <div className="card mb-8 bg-gradient-to-r from-primary-600 to-purple-600 text-white">
          <div className="flex justify-between items-center">
            <div>
              <h2 className="text-2xl font-bold mb-2">
                {user?.subscription_tier === 'PRO' ? '⭐ PRO Member' : '🆓 Free Plan'}
              </h2>
              <p className="text-gray-100">
                {user?.is_pro
                  ? 'Enjoy unlimited conversions and zero ads!'
                  : 'Upgrade to PRO for unlimited conversions'}
              </p>
            </div>
            {!user?.is_pro && (
              <Link to="/pricing" className="bg-white text-primary-600 px-6 py-3 rounded-lg font-semibold hover:bg-gray-100 transition-colors">
                Upgrade Now
              </Link>
            )}
          </div>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className="card">
            <div className="text-3xl mb-2">📊</div>
            <div className="text-3xl font-bold text-primary-600">
              {analytics?.conversions.total || 0}
            </div>
            <div className="text-gray-600 mt-1">Total Conversions</div>
          </div>

          <div className="card">
            <div className="text-3xl mb-2">✅</div>
            <div className="text-3xl font-bold text-green-600">
              {analytics?.conversions.successful || 0}
            </div>
            <div className="text-gray-600 mt-1">Successful</div>
          </div>

          <div className="card">
            <div className="text-3xl mb-2">📁</div>
            <div className="text-3xl font-bold text-purple-600">
              {analytics?.storage.total_processed_mb.toFixed(2) || 0} MB
            </div>
            <div className="text-gray-600 mt-1">Total Processed</div>
          </div>

          <div className="card">
            <div className="text-3xl mb-2">🔥</div>
            <div className="text-3xl font-bold text-orange-600">
              {analytics?.conversions.daily_remaining}
            </div>
            <div className="text-gray-600 mt-1">Daily Remaining</div>
          </div>
        </div>

        {/* PRO Benefits */}
        {user?.is_pro && (
          <div className="card mb-8 bg-gradient-to-r from-green-50 to-emerald-50 border border-green-200">
            <h3 className="text-xl font-bold mb-4 text-green-800">💰 Your PRO Benefits</h3>
            <div className="grid md:grid-cols-2 gap-4">
              <div className="flex items-center space-x-3">
                <span className="text-2xl">🚫</span>
                <div>
                  <div className="font-semibold">Ads Blocked</div>
                  <div className="text-sm text-gray-600">
                    {analytics?.subscription.ads_blocked || 0} ads blocked
                  </div>
                </div>
              </div>
              <div className="flex items-center space-x-3">
                <span className="text-2xl">💵</span>
                <div>
                  <div className="font-semibold">Estimated Savings</div>
                  <div className="text-sm text-gray-600">
                    {analytics?.subscription.estimated_savings || '$0.00'} in time value
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Favorite Tools */}
        <div className="card">
          <h3 className="text-xl font-bold mb-4">Your Favorite Tools</h3>
          {analytics?.favorite_tools && analytics.favorite_tools.length > 0 ? (
            <div className="space-y-3">
              {analytics.favorite_tools.map((tool, index) => (
                <div key={index} className="flex justify-between items-center py-2 border-b last:border-b-0">
                  <span className="font-medium">{tool.tool.replace(/_/g, ' ')}</span>
                  <span className="text-gray-600">{tool.count} uses</span>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-gray-600">No conversions yet. Start using our tools!</p>
          )}
        </div>

        {/* Quick Actions */}
        <div className="mt-8">
          <h3 className="text-xl font-bold mb-4">Quick Actions</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <Link to="/tool/PDF_TO_WORD" className="card hover:shadow-xl transition-shadow">
              <div className="text-center">
                <div className="text-4xl mb-2">📄</div>
                <div className="font-semibold">PDF to Word</div>
              </div>
            </Link>
            <Link to="/tool/MERGE_PDF" className="card hover:shadow-xl transition-shadow">
              <div className="text-center">
                <div className="text-4xl mb-2">🔗</div>
                <div className="font-semibold">Merge PDF</div>
              </div>
            </Link>
            <Link to="/tool/COMPRESS_PDF" className="card hover:shadow-xl transition-shadow">
              <div className="text-center">
                <div className="text-4xl mb-2">🗜️</div>
                <div className="font-semibold">Compress PDF</div>
              </div>
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DashboardPage;
