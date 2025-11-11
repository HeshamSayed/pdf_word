import React, { useState, useCallback } from 'react';
import { useParams } from 'react-router-dom';
import { useDropzone } from 'react-dropzone';
import { useAppDispatch, useAppSelector } from '../hooks/useRedux';
import { uploadAndConvert, checkConversionStatus } from '../store/slices/toolsSlice';
import { toast } from 'react-toastify';
import api from '../services/api';
import InterstitialAd from '../components/ads/InterstitialAd';
import AdSense from '../components/ads/AdSense';

const ToolPage: React.FC = () => {
  const { toolId } = useParams<{ toolId: string }>();
  const dispatch = useAppDispatch();
  const { tools, loading } = useAppSelector((state) => state.tools);
  const { user } = useAppSelector((state) => state.auth);

  const [file, setFile] = useState<File | null>(null);
  const [converting, setConverting] = useState(false);
  const [conversionId, setConversionId] = useState<string | null>(null);
  const [showAd, setShowAd] = useState(false);
  const [downloadUrl, setDownloadUrl] = useState<string | null>(null);

  const tool = tools.find((t) => t.id === toolId);

  const onDrop = useCallback((acceptedFiles: File[]) => {
    if (acceptedFiles.length > 0) {
      setFile(acceptedFiles[0]);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
    },
    maxFiles: 1,
  });

  const handleConvert = async () => {
    if (!file || !toolId) return;

    if (user && !user.is_pro && user.daily_conversions >= 2) {
      toast.error('Daily limit reached. Upgrade to PRO for unlimited conversions!');
      return;
    }

    try {
      setConverting(true);

      // Show interstitial ad for free users during processing
      if (!user?.is_pro) {
        setShowAd(true);
      }

      const result = await dispatch(uploadAndConvert({ file, tool: toolId })).unwrap();
      setConversionId(result.conversion_id);

      // Poll for conversion status
      const pollStatus = setInterval(async () => {
        const status = await dispatch(checkConversionStatus(result.conversion_id)).unwrap();

        if (status.status === 'COMPLETED') {
          clearInterval(pollStatus);
          setConverting(false);
          setShowAd(false);
          toast.success('Conversion completed!');
          setDownloadUrl(`/api/v1/tools/download/${result.conversion_id}/`);
        } else if (status.status === 'FAILED') {
          clearInterval(pollStatus);
          setConverting(false);
          setShowAd(false);
          toast.error(status.error_message || 'Conversion failed');
        }
      }, 2000);

      // Timeout after 5 minutes
      setTimeout(() => {
        clearInterval(pollStatus);
        if (converting) {
          setConverting(false);
          setShowAd(false);
          toast.error('Conversion timeout');
        }
      }, 300000);

    } catch (error: any) {
      setConverting(false);
      setShowAd(false);
      toast.error(error.error || 'Upload failed');
    }
  };

  const handleDownload = async () => {
    if (!conversionId) return;

    try {
      const response = await api.downloadFile(conversionId);
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `converted_${file?.name || 'file'}`);
      document.body.appendChild(link);
      link.click();
      link.remove();

      // Increment ads blocked counter for PRO users
      if (user?.is_pro) {
        toast.success(`You've blocked ${user.ads_blocked_count + 1} ads so far!`);
      }
    } catch (error) {
      toast.error('Download failed');
    }
  };

  if (!tool) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-16 text-center">
        <h1 className="text-2xl font-bold">Tool not found</h1>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto px-4 py-16">
      {/* Interstitial Ad */}
      <InterstitialAd show={showAd} onClose={() => setShowAd(false)} />

      {/* Tool Header */}
      <div className="text-center mb-12">
        <span className="text-6xl mb-4 block">{tool.icon}</span>
        <h1 className="text-4xl font-bold mb-4">{tool.name}</h1>
        <p className="text-xl text-gray-600">{tool.description}</p>
      </div>

      {/* AdSense - Above Upload */}
      <AdSense slot="above-upload" format="rectangle" className="mb-8" />

      {/* Upload Zone */}
      <div className="card mb-8">
        {!file ? (
          <div
            {...getRootProps()}
            className={`border-2 border-dashed rounded-lg p-12 text-center cursor-pointer transition-colors ${
              isDragActive ? 'border-primary-600 bg-primary-50' : 'border-gray-300 hover:border-primary-400'
            }`}
          >
            <input {...getInputProps()} />
            <div className="text-5xl mb-4">📁</div>
            <p className="text-lg font-semibold mb-2">
              {isDragActive ? 'Drop the file here' : 'Click or drag file to upload'}
            </p>
            <p className="text-gray-600">
              Maximum file size: {user?.is_pro ? '100MB' : '10MB'}
            </p>
          </div>
        ) : (
          <div>
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center space-x-3">
                <span className="text-3xl">📄</span>
                <div>
                  <p className="font-semibold">{file.name}</p>
                  <p className="text-sm text-gray-600">
                    {(file.size / 1024 / 1024).toFixed(2)} MB
                  </p>
                </div>
              </div>
              <button
                onClick={() => setFile(null)}
                className="text-red-600 hover:text-red-700"
              >
                Remove
              </button>
            </div>

            {!converting && !downloadUrl && (
              <button
                onClick={handleConvert}
                className="btn-primary w-full"
                disabled={loading}
              >
                Convert Now
              </button>
            )}

            {converting && (
              <div className="text-center py-8">
                <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mb-4"></div>
                <p className="text-gray-600">Processing your file...</p>
                {!user?.is_pro && (
                  <p className="text-sm text-gray-500 mt-2">
                    PRO users get 5x faster processing!
                  </p>
                )}
              </div>
            )}

            {downloadUrl && (
              <div className="text-center py-8">
                <div className="text-5xl mb-4">✅</div>
                <p className="text-xl font-semibold mb-4">Conversion Complete!</p>
                <button onClick={handleDownload} className="btn-primary">
                  Download File
                </button>
              </div>
            )}
          </div>
        )}
      </div>

      {/* AdSense - Below Upload */}
      <AdSense slot="below-upload" format="rectangle" className="mb-8" />

      {/* Features */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-12">
        <div className="text-center">
          <div className="text-3xl mb-2">🔒</div>
          <h3 className="font-semibold mb-1">Secure</h3>
          <p className="text-sm text-gray-600">Files deleted after 1 hour</p>
        </div>
        <div className="text-center">
          <div className="text-3xl mb-2">⚡</div>
          <h3 className="font-semibold mb-1">Fast</h3>
          <p className="text-sm text-gray-600">Lightning-fast processing</p>
        </div>
        <div className="text-center">
          <div className="text-3xl mb-2">✨</div>
          <h3 className="font-semibold mb-1">Quality</h3>
          <p className="text-sm text-gray-600">95%+ accuracy</p>
        </div>
      </div>
    </div>
  );
};

export default ToolPage;
