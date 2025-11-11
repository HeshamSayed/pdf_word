import React, { useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAppDispatch, useAppSelector } from '../hooks/useRedux';
import { fetchTools } from '../store/slices/toolsSlice';
import AdSense from '../components/ads/AdSense';

const HomePage: React.FC = () => {
  const dispatch = useAppDispatch();
  const { tools, loading } = useAppSelector((state) => state.tools);
  const { user } = useAppSelector((state) => state.auth);

  useEffect(() => {
    dispatch(fetchTools());
  }, [dispatch]);

  return (
    <div className="min-h-screen">
      {/* Hero Section */}
      <section className="bg-gradient-to-r from-primary-600 to-purple-600 text-white py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h1 className="text-5xl font-bold mb-6">
            Fast, Secure PDF Tools
          </h1>
          <p className="text-xl mb-8 text-gray-100">
            Convert, merge, compress, and edit PDF files online for free
          </p>
          <div className="flex justify-center space-x-4">
            <Link to="/pricing" className="bg-white text-primary-600 px-8 py-3 rounded-lg font-semibold hover:bg-gray-100 transition-colors">
              Get PRO - $9.99/mo
            </Link>
            <a href="#tools" className="border-2 border-white px-8 py-3 rounded-lg font-semibold hover:bg-white hover:text-primary-600 transition-colors">
              Browse Tools
            </a>
          </div>
        </div>
      </section>

      {/* AdSense - Header Banner (Desktop only) */}
      <AdSense
        slot="header-banner"
        format="horizontal"
        className="max-w-7xl mx-auto my-4 hidden md:block"
      />

      {/* Tools Grid */}
      <section id="tools" className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <h2 className="text-3xl font-bold text-center mb-12">
          All PDF Tools
        </h2>

        {loading ? (
          <div className="text-center">
            <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {tools.map((tool) => (
              <Link
                key={tool.id}
                to={`/tool/${tool.id}`}
                className="card hover:shadow-xl transition-shadow duration-200"
              >
                <div className="flex items-start space-x-4">
                  <span className="text-4xl">{tool.icon}</span>
                  <div className="flex-1">
                    <h3 className="text-xl font-semibold mb-2">{tool.name}</h3>
                    <p className="text-gray-600 text-sm">{tool.description}</p>
                    {tool.popular && (
                      <span className="inline-block mt-2 bg-primary-100 text-primary-600 text-xs px-2 py-1 rounded">
                        Popular
                      </span>
                    )}
                  </div>
                </div>
              </Link>
            ))}
          </div>
        )}
      </section>

      {/* AdSense - Content Ad */}
      <AdSense
        slot="content-ad"
        format="rectangle"
        className="max-w-3xl mx-auto my-8"
      />

      {/* Features Section */}
      <section className="bg-gray-100 py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <h2 className="text-3xl font-bold text-center mb-12">
            Why Choose Us?
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="text-center">
              <div className="text-4xl mb-4">⚡</div>
              <h3 className="text-xl font-semibold mb-2">Lightning Fast</h3>
              <p className="text-gray-600">
                5x faster processing with PRO subscription
              </p>
            </div>
            <div className="text-center">
              <div className="text-4xl mb-4">🔒</div>
              <h3 className="text-xl font-semibold mb-2">Secure & Private</h3>
              <p className="text-gray-600">
                Files automatically deleted after 1 hour
              </p>
            </div>
            <div className="text-center">
              <div className="text-4xl mb-4">✨</div>
              <h3 className="text-xl font-semibold mb-2">High Quality</h3>
              <p className="text-gray-600">
                95%+ conversion accuracy guaranteed
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      {!user?.is_pro && (
        <section className="bg-primary-600 text-white py-16">
          <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
            <h2 className="text-3xl font-bold mb-4">
              Ready to go PRO?
            </h2>
            <p className="text-xl mb-8">
              Unlimited conversions, no ads, priority processing for just $9.99/month
            </p>
            <Link
              to="/pricing"
              className="bg-white text-primary-600 px-8 py-3 rounded-lg font-semibold inline-block hover:bg-gray-100 transition-colors"
            >
              Start 7-Day Free Trial
            </Link>
          </div>
        </section>
      )}
    </div>
  );
};

export default HomePage;
