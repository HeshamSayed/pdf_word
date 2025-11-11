import React, { useEffect } from 'react';
import { useAppSelector } from '../../hooks/useRedux';

interface AdSenseProps {
  slot: string;
  format?: 'auto' | 'fluid' | 'rectangle' | 'vertical' | 'horizontal';
  style?: React.CSSProperties;
  className?: string;
}

const AdSense: React.FC<AdSenseProps> = ({
  slot,
  format = 'auto',
  style = {},
  className = ''
}) => {
  const { user } = useAppSelector((state) => state.auth);

  useEffect(() => {
    try {
      // @ts-ignore
      (window.adsbygoogle = window.adsbygoogle || []).push({});
    } catch (err) {
      console.error('AdSense error:', err);
    }
  }, []);

  // Don't show ads for PRO users or users in trial
  if (user && user.is_pro) {
    return null;
  }

  // Calculate ad reduction for logged-in free users (30% fewer ads)
  if (user && !user.is_pro && Math.random() < 0.3) {
    return null;
  }

  return (
    <div className={`adsense-container ${className}`} style={style}>
      <ins
        className="adsbygoogle"
        style={{ display: 'block', ...style }}
        data-ad-client={process.env.REACT_APP_ADSENSE_CLIENT_ID}
        data-ad-slot={slot}
        data-ad-format={format}
        data-full-width-responsive="true"
      />
    </div>
  );
};

export default AdSense;
