import React, { useEffect, useState } from 'react';
import { Line, Bar, Doughnut } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import api from '../services/api';

// Register ChartJS components
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend
);

interface DashboardMetrics {
  users: {
    total: number;
    pro: number;
    trial: number;
    new_30d: number;
  };
  conversions: {
    total: number;
    successful: number;
    last_30_days: number;
    success_rate: number;
    avg_processing_time: number;
  };
  revenue: {
    total: number;
    last_30_days: number;
    mrr: number;
    active_subscriptions: number;
  };
  popular_tools: Array<{ tool: string; count: number }>;
}

const AdminDashboardPage: React.FC = () => {
  const [metrics, setMetrics] = useState<DashboardMetrics | null>(null);
  const [revenueData, setRevenueData] = useState<any>(null);
  const [conversionData, setConversionData] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      // Fetch metrics
      const metricsRes = await api.getProfile(); // Replace with actual admin endpoint
      // setMetrics(metricsRes.data);

      // Mock data for demonstration
      setMetrics({
        users: {
          total: 15243,
          pro: 1089,
          trial: 234,
          new_30d: 2341,
        },
        conversions: {
          total: 234567,
          successful: 228934,
          last_30_days: 45678,
          success_rate: 97.6,
          avg_processing_time: 3.2,
        },
        revenue: {
          total: 52341.45,
          last_30_days: 12456.78,
          mrr: 10879.11,
          active_subscriptions: 1089,
        },
        popular_tools: [
          { tool: 'PDF_TO_WORD', count: 45678 },
          { tool: 'MERGE_PDF', count: 34567 },
          { tool: 'COMPRESS_PDF', count: 28934 },
          { tool: 'PDF_TO_JPG', count: 19823 },
          { tool: 'SPLIT_PDF', count: 15678 },
        ],
      });

      // Mock revenue chart data
      setRevenueData({
        labels: ['Week 1', 'Week 2', 'Week 3', 'Week 4'],
        datasets: [
          {
            label: 'AdSense Revenue',
            data: [1200, 1500, 1800, 2100],
            borderColor: 'rgb(59, 130, 246)',
            backgroundColor: 'rgba(59, 130, 246, 0.5)',
          },
          {
            label: 'Subscription Revenue',
            data: [800, 950, 1100, 1250],
            borderColor: 'rgb(16, 185, 129)',
            backgroundColor: 'rgba(16, 185, 129, 0.5)',
          },
        ],
      });

      // Mock conversion chart data
      setConversionData({
        labels: metrics?.popular_tools.map((t) => t.tool) || [],
        datasets: [
          {
            label: 'Tool Usage',
            data: metrics?.popular_tools.map((t) => t.count) || [],
            backgroundColor: [
              'rgba(255, 99, 132, 0.8)',
              'rgba(54, 162, 235, 0.8)',
              'rgba(255, 206, 86, 0.8)',
              'rgba(75, 192, 192, 0.8)',
              'rgba(153, 102, 255, 0.8)',
            ],
          },
        ],
      });
    } catch (error) {
      console.error('Failed to fetch dashboard data');
    } finally {
      setLoading(false);
    }
  };

  if (loading || !metrics) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2">Admin Dashboard</h1>
          <p className="text-gray-600">Real-time platform metrics and analytics</p>
        </div>

        {/* Metrics Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          {/* Total Users */}
          <div className="card bg-gradient-to-br from-blue-500 to-blue-600 text-white">
            <div className="text-sm font-medium opacity-90">Total Users</div>
            <div className="text-3xl font-bold mt-2">{metrics.users.total.toLocaleString()}</div>
            <div className="text-sm mt-2 opacity-75">
              +{metrics.users.new_30d.toLocaleString()} this month
            </div>
          </div>

          {/* PRO Subscribers */}
          <div className="card bg-gradient-to-br from-green-500 to-green-600 text-white">
            <div className="text-sm font-medium opacity-90">PRO Subscribers</div>
            <div className="text-3xl font-bold mt-2">{metrics.users.pro.toLocaleString()}</div>
            <div className="text-sm mt-2 opacity-75">
              MRR: ${metrics.revenue.mrr.toLocaleString()}
            </div>
          </div>

          {/* Total Revenue */}
          <div className="card bg-gradient-to-br from-purple-500 to-purple-600 text-white">
            <div className="text-sm font-medium opacity-90">Total Revenue</div>
            <div className="text-3xl font-bold mt-2">
              ${metrics.revenue.total.toLocaleString()}
            </div>
            <div className="text-sm mt-2 opacity-75">
              ${metrics.revenue.last_30_days.toLocaleString()} last 30d
            </div>
          </div>

          {/* Total Conversions */}
          <div className="card bg-gradient-to-br from-orange-500 to-orange-600 text-white">
            <div className="text-sm font-medium opacity-90">Total Conversions</div>
            <div className="text-3xl font-bold mt-2">
              {metrics.conversions.total.toLocaleString()}
            </div>
            <div className="text-sm mt-2 opacity-75">
              {metrics.conversions.success_rate}% success rate
            </div>
          </div>
        </div>

        {/* Charts Row */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
          {/* Revenue Chart */}
          <div className="card">
            <h3 className="text-xl font-bold mb-4">Revenue Trend</h3>
            {revenueData && <Line data={revenueData} options={{ responsive: true }} />}
          </div>

          {/* Tool Usage Chart */}
          <div className="card">
            <h3 className="text-xl font-bold mb-4">Popular Tools</h3>
            {conversionData && <Doughnut data={conversionData} options={{ responsive: true }} />}
          </div>
        </div>

        {/* Activity Tables */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Recent Users */}
          <div className="card">
            <h3 className="text-xl font-bold mb-4">Recent Signups</h3>
            <div className="space-y-3">
              {[1, 2, 3, 4, 5].map((i) => (
                <div key={i} className="flex justify-between items-center py-2 border-b">
                  <div>
                    <div className="font-medium">user{i}@example.com</div>
                    <div className="text-sm text-gray-600">Free Plan</div>
                  </div>
                  <div className="text-sm text-gray-500">2 hours ago</div>
                </div>
              ))}
            </div>
          </div>

          {/* Recent Conversions */}
          <div className="card">
            <h3 className="text-xl font-bold mb-4">Recent Conversions</h3>
            <div className="space-y-3">
              {[1, 2, 3, 4, 5].map((i) => (
                <div key={i} className="flex justify-between items-center py-2 border-b">
                  <div>
                    <div className="font-medium">PDF to Word</div>
                    <div className="text-sm text-gray-600">user@example.com</div>
                  </div>
                  <span className="px-2 py-1 bg-green-100 text-green-800 rounded text-sm">
                    Success
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* System Status */}
        <div className="mt-6 card">
          <h3 className="text-xl font-bold mb-4">System Status</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="flex items-center space-x-3">
              <div className="w-3 h-3 bg-green-500 rounded-full animate-pulse"></div>
              <div>
                <div className="font-medium">Database</div>
                <div className="text-sm text-gray-600">Healthy</div>
              </div>
            </div>
            <div className="flex items-center space-x-3">
              <div className="w-3 h-3 bg-green-500 rounded-full animate-pulse"></div>
              <div>
                <div className="font-medium">Celery Workers</div>
                <div className="text-sm text-gray-600">4 active</div>
              </div>
            </div>
            <div className="flex items-center space-x-3">
              <div className="w-3 h-3 bg-green-500 rounded-full animate-pulse"></div>
              <div>
                <div className="font-medium">Redis</div>
                <div className="text-sm text-gray-600">Connected</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AdminDashboardPage;
