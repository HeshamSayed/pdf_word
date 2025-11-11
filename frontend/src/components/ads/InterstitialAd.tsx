import React, { useState, useEffect } from 'react';
import { useAppSelector } from '../../hooks/useRedux';

interface InterstitialAdProps {
  show: boolean;
  onClose: () => void;
}

const InterstitialAd: React.FC<InterstitialAdProps> = ({ show, onClose }) => {
  const { user } = useAppSelector((state) => state.auth);
  const [countdown, setCountdown] = useState(5);
  const [canSkip, setCanSkip] = useState(false);

  useEffect(() => {
    if (show && countdown > 0) {
      const timer = setTimeout(() => {
        setCountdown(countdown - 1);
        if (countdown === 3) {
          setCanSkip(true);
        }
      }, 1000);
      return () => clearTimeout(timer);
    }
  }, [show, countdown]);

  // Don't show for PRO users
  if (user && user.is_pro) {
    return null;
  }

  if (!show) {
    return null;
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-75">
      <div className="relative bg-white rounded-lg p-6 max-w-2xl w-full mx-4">
        {/* Skip button */}
        {canSkip && (
          <button
            onClick={onClose}
            className="absolute top-4 right-4 bg-primary-600 text-white px-4 py-2 rounded-lg hover:bg-primary-700 transition-colors"
          >
            Skip Ad ({countdown}s)
          </button>
        )}

        {/* Ad content */}
        <div className="text-center">
          <h3 className="text-xl font-bold mb-4">Your file is processing...</h3>
          <p className="text-gray-600 mb-6">
            This will only take a moment. Upgrade to PRO to skip ads forever!
          </p>

          {/* AdSense unit */}
          <div className="min-h-[250px] flex items-center justify-center bg-gray-100 rounded-lg">
            <ins
              className="adsbygoogle"
              style={{ display: 'block', width: '100%', height: '250px' }}
              data-ad-client={process.env.REACT_APP_ADSENSE_CLIENT_ID}
              data-ad-slot="interstitial-slot"
              data-ad-format="fluid"
            />
          </div>

          {!canSkip && (
            <p className="mt-4 text-sm text-gray-500">
              You can skip this ad in {countdown} seconds
            </p>
          )}
        </div>
      </div>
    </div>
  );
};

export default InterstitialAd;
