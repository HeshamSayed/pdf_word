import React, { useEffect, useState } from 'react';
import { useAppSelector } from '../hooks/useRedux';
import api from '../services/api';
import { Conversion } from '../types';
import { toast } from 'react-toastify';
import { Link } from 'react-router-dom';

const ConversionHistoryPage: React.FC = () => {
  const { user } = useAppSelector((state) => state.auth);
  const [conversions, setConversions] = useState<Conversion[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<'all' | 'completed' | 'failed'>('all');

  useEffect(() => {
    fetchHistory();
  }, []);

  const fetchHistory = async () => {
    try {
      const response = await api.getConversionHistory();
      setConversions(response.data);
    } catch (error) {
      toast.error('Failed to load conversion history');
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = async (conversionId: string, filename: string) => {
    try {
      const response = await api.downloadFile(conversionId);
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', filename);
      document.body.appendChild(link);
      link.click();
      link.remove();
      toast.success('Download started');
    } catch (error) {
      toast.error('Download failed');
    }
  };

  const filteredConversions = conversions.filter((conv) => {
    if (filter === 'all') return true;
    if (filter === 'completed') return conv.status === 'COMPLETED';
    if (filter === 'failed') return conv.status === 'FAILED';
    return true;
  });

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleString();
  };

  const formatFileSize = (bytes: number) => {
    return (bytes / (1024 * 1024)).toFixed(2) + ' MB';
  };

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
          <h1 className="text-3xl font-bold mb-2">Conversion History</h1>
          <p className="text-gray-600">
            View and download your past conversions (files are kept for 30 days)
          </p>
        </div>

        {/* Filter Tabs */}
        <div className="flex space-x-4 mb-6">
          <button
            onClick={() => setFilter('all')}
            className={`px-4 py-2 rounded-lg font-medium transition-colors ${
              filter === 'all'
                ? 'bg-primary-600 text-white'
                : 'bg-white text-gray-700 hover:bg-gray-100'
            }`}
          >
            All ({conversions.length})
          </button>
          <button
            onClick={() => setFilter('completed')}
            className={`px-4 py-2 rounded-lg font-medium transition-colors ${
              filter === 'completed'
                ? 'bg-primary-600 text-white'
                : 'bg-white text-gray-700 hover:bg-gray-100'
            }`}
          >
            Completed ({conversions.filter((c) => c.status === 'COMPLETED').length})
          </button>
          <button
            onClick={() => setFilter('failed')}
            className={`px-4 py-2 rounded-lg font-medium transition-colors ${
              filter === 'failed'
                ? 'bg-primary-600 text-white'
                : 'bg-white text-gray-700 hover:bg-gray-100'
            }`}
          >
            Failed ({conversions.filter((c) => c.status === 'FAILED').length})
          </button>
        </div>

        {/* Conversions List */}
        {filteredConversions.length === 0 ? (
          <div className="card text-center py-12">
            <div className="text-6xl mb-4">📄</div>
            <h3 className="text-xl font-semibold mb-2">No conversions yet</h3>
            <p className="text-gray-600 mb-6">Start converting files to see them here</p>
            <Link to="/" className="btn-primary inline-block">
              Browse Tools
            </Link>
          </div>
        ) : (
          <div className="space-y-4">
            {filteredConversions.map((conversion) => (
              <div key={conversion.id} className="card hover:shadow-xl transition-shadow">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-4 flex-1">
                    {/* Status Icon */}
                    <div className="text-3xl">
                      {conversion.status === 'COMPLETED' && '✅'}
                      {conversion.status === 'PROCESSING' && '⏳'}
                      {conversion.status === 'PENDING' && '⏱️'}
                      {conversion.status === 'FAILED' && '❌'}
                    </div>

                    {/* Conversion Info */}
                    <div className="flex-1">
                      <h3 className="font-semibold text-lg">{conversion.tool_display}</h3>
                      <p className="text-sm text-gray-600">{conversion.original_filename}</p>
                      <div className="flex items-center space-x-4 mt-2 text-sm text-gray-500">
                        <span>📅 {formatDate(conversion.created_at)}</span>
                        <span>📦 {formatFileSize(conversion.input_file_size)}</span>
                        {conversion.processing_time && (
                          <span>⚡ {conversion.processing_time.toFixed(2)}s</span>
                        )}
                        {conversion.size_reduction_percentage && conversion.size_reduction_percentage > 0 && (
                          <span className="text-green-600 font-medium">
                            🗜️ {conversion.size_reduction_percentage}% reduced
                          </span>
                        )}
                      </div>
                    </div>

                    {/* Status Badge */}
                    <div>
                      <span
                        className={`px-3 py-1 rounded-full text-sm font-semibold ${
                          conversion.status === 'COMPLETED'
                            ? 'bg-green-100 text-green-800'
                            : conversion.status === 'FAILED'
                            ? 'bg-red-100 text-red-800'
                            : 'bg-yellow-100 text-yellow-800'
                        }`}
                      >
                        {conversion.status_display}
                      </span>
                    </div>
                  </div>

                  {/* Actions */}
                  <div className="ml-4">
                    {conversion.status === 'COMPLETED' && (
                      <button
                        onClick={() =>
                          handleDownload(conversion.id, conversion.original_filename)
                        }
                        className="btn-primary"
                      >
                        Download
                      </button>
                    )}
                    {conversion.status === 'FAILED' && conversion.error_message && (
                      <button
                        onClick={() => toast.error(conversion.error_message)}
                        className="text-red-600 hover:underline"
                      >
                        View Error
                      </button>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Upgrade CTA for free users */}
        {!user?.is_pro && filteredConversions.length > 0 && (
          <div className="mt-8 card bg-gradient-to-r from-primary-600 to-purple-600 text-white">
            <div className="flex justify-between items-center">
              <div>
                <h3 className="text-xl font-bold mb-2">Keep Your Files Longer</h3>
                <p className="text-gray-100">
                  PRO users get 90-day file retention + priority processing
                </p>
              </div>
              <Link to="/pricing" className="bg-white text-primary-600 px-6 py-3 rounded-lg font-semibold hover:bg-gray-100">
                Upgrade to PRO
              </Link>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default ConversionHistoryPage;
