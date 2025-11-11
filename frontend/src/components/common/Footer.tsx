import React from 'react';
import { Link } from 'react-router-dom';

const Footer: React.FC = () => {
  const currentYear = new Date().getFullYear();

  return (
    <footer className="bg-gray-900 text-white mt-auto">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
          {/* Brand */}
          <div>
            <h3 className="text-xl font-bold mb-4">📄 PDF Tools</h3>
            <p className="text-gray-400 text-sm">
              The fastest and most secure way to convert, merge, and edit PDF files online.
            </p>
          </div>

          {/* Tools */}
          <div>
            <h4 className="font-semibold mb-4">Popular Tools</h4>
            <ul className="space-y-2 text-sm text-gray-400">
              <li><Link to="/tool/PDF_TO_WORD" className="hover:text-white transition-colors">PDF to Word</Link></li>
              <li><Link to="/tool/MERGE_PDF" className="hover:text-white transition-colors">Merge PDF</Link></li>
              <li><Link to="/tool/COMPRESS_PDF" className="hover:text-white transition-colors">Compress PDF</Link></li>
              <li><Link to="/tool/PDF_TO_JPG" className="hover:text-white transition-colors">PDF to JPG</Link></li>
              <li><Link to="/tool/SPLIT_PDF" className="hover:text-white transition-colors">Split PDF</Link></li>
            </ul>
          </div>

          {/* Company */}
          <div>
            <h4 className="font-semibold mb-4">Company</h4>
            <ul className="space-y-2 text-sm text-gray-400">
              <li><Link to="/pricing" className="hover:text-white transition-colors">Pricing</Link></li>
              <li><a href="#" className="hover:text-white transition-colors">About Us</a></li>
              <li><a href="#" className="hover:text-white transition-colors">Contact</a></li>
              <li><a href="#" className="hover:text-white transition-colors">Blog</a></li>
            </ul>
          </div>

          {/* Legal */}
          <div>
            <h4 className="font-semibold mb-4">Legal</h4>
            <ul className="space-y-2 text-sm text-gray-400">
              <li><a href="#" className="hover:text-white transition-colors">Privacy Policy</a></li>
              <li><a href="#" className="hover:text-white transition-colors">Terms of Service</a></li>
              <li><a href="#" className="hover:text-white transition-colors">Cookie Policy</a></li>
            </ul>
          </div>
        </div>

        <div className="border-t border-gray-800 mt-8 pt-8 text-center text-sm text-gray-400">
          <p>&copy; {currentYear} PDF Tools. All rights reserved.</p>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
