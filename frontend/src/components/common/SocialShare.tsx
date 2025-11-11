import React from 'react';
import {
  FacebookShareButton,
  TwitterShareButton,
  LinkedinShareButton,
  WhatsappShareButton,
  EmailShareButton,
  FacebookIcon,
  TwitterIcon,
  LinkedinIcon,
  WhatsappIcon,
  EmailIcon,
} from 'react-share';

interface SocialShareProps {
  url?: string;
  title?: string;
  description?: string;
}

const SocialShare: React.FC<SocialShareProps> = ({
  url = window.location.href,
  title = 'Check out PDF Tools - Free Online PDF Converter',
  description = 'Convert, merge, and edit PDF files for free. Fast, secure, and easy to use.',
}) => {
  const iconSize = 40;

  return (
    <div className="card">
      <h3 className="text-lg font-semibold mb-4">Share with Friends</h3>
      <p className="text-gray-600 text-sm mb-4">
        Share PDF Tools and help others discover our free PDF conversion service!
      </p>

      <div className="flex space-x-3">
        <FacebookShareButton url={url} quote={title}>
          <FacebookIcon size={iconSize} round />
        </FacebookShareButton>

        <TwitterShareButton url={url} title={title}>
          <TwitterIcon size={iconSize} round />
        </TwitterShareButton>

        <LinkedinShareButton url={url} title={title} summary={description}>
          <LinkedinIcon size={iconSize} round />
        </LinkedinShareButton>

        <WhatsappShareButton url={url} title={title}>
          <WhatsappIcon size={iconSize} round />
        </WhatsappShareButton>

        <EmailShareButton url={url} subject={title} body={description}>
          <EmailIcon size={iconSize} round />
        </EmailShareButton>
      </div>

      {/* Copy Link Button */}
      <div className="mt-4 pt-4 border-t border-gray-200">
        <div className="flex items-center space-x-2">
          <input
            type="text"
            value={url}
            readOnly
            className="flex-1 px-3 py-2 border border-gray-300 rounded-lg text-sm"
          />
          <button
            onClick={() => {
              navigator.clipboard.writeText(url);
              alert('Link copied to clipboard!');
            }}
            className="btn-secondary py-2"
          >
            Copy Link
          </button>
        </div>
      </div>
    </div>
  );
};

export default SocialShare;
