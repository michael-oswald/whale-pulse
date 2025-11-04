'use client';

import React, { useState, useEffect } from 'react';
import AlertCard from './components/AlertCard';

type TradingSignal = 'ALL' | 'BULLISH' | 'BEARISH' | 'NEUTRAL';

export default function Home() {
  const [alerts, setAlerts] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filter, setFilter] = useState<TradingSignal>('ALL');

  const fetchAlerts = async () => {
    try {
      setLoading(true);
      const url = filter === 'ALL'
        ? '/api/alerts'
        : `/api/alerts?signal=${filter}`;

      const response = await fetch(url);
      const data = await response.json();

      if (data.success) {
        setAlerts(data.alerts);
        setError(null);
      } else {
        setError(data.error || 'Failed to fetch alerts');
      }
    } catch (err: any) {
      setError(err.message || 'Failed to fetch alerts');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAlerts();
    // Auto-refresh every 30 seconds
    const interval = setInterval(fetchAlerts, 30000);
    return () => clearInterval(interval);
  }, [filter]);

  return (
    <main className="min-h-screen bg-gray-50 dark:bg-gray-900">
      {/* Header */}
      <header className="bg-white dark:bg-gray-800 shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900 dark:text-white flex items-center">
                🐋 Whale Pulse
              </h1>
              <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">
                AI-Powered Crypto Whale Tracker - Real-time trading signals from blockchain data
              </p>
            </div>
            <div className="flex items-center space-x-4">
              <a
                href="https://github.com/yourusername/whale-pulse"
                target="_blank"
                rel="noopener noreferrer"
                className="text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200"
              >
                <svg className="w-6 h-6" fill="currentColor" viewBox="0 0 24 24">
                  <path fillRule="evenodd" d="M12 2C6.477 2 2 6.484 2 12.017c0 4.425 2.865 8.18 6.839 9.504.5.092.682-.217.682-.483 0-.237-.008-.868-.013-1.703-2.782.605-3.369-1.343-3.369-1.343-.454-1.158-1.11-1.466-1.11-1.466-.908-.62.069-.608.069-.608 1.003.07 1.531 1.032 1.531 1.032.892 1.53 2.341 1.088 2.91.832.092-.647.35-1.088.636-1.338-2.22-.253-4.555-1.113-4.555-4.951 0-1.093.39-1.988 1.029-2.688-.103-.253-.446-1.272.098-2.65 0 0 .84-.27 2.75 1.026A9.564 9.564 0 0112 6.844c.85.004 1.705.115 2.504.337 1.909-1.296 2.747-1.027 2.747-1.027.546 1.379.202 2.398.1 2.651.64.7 1.028 1.595 1.028 2.688 0 3.848-2.339 4.695-4.566 4.943.359.309.678.92.678 1.855 0 1.338-.012 2.419-.012 2.747 0 .268.18.58.688.482A10.019 10.019 0 0022 12.017C22 6.484 17.522 2 12 2z" clipRule="evenodd" />
                </svg>
              </a>
            </div>
          </div>
        </div>
      </header>

      {/* Filters */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-4">
          <div className="flex items-center space-x-2">
            <span className="text-sm font-medium text-gray-700 dark:text-gray-300 mr-2">
              Filter:
            </span>
            {(['ALL', 'BULLISH', 'BEARISH', 'NEUTRAL'] as TradingSignal[]).map((signal) => (
              <button
                key={signal}
                onClick={() => setFilter(signal)}
                className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                  filter === signal
                    ? 'bg-blue-500 text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200 dark:bg-gray-700 dark:text-gray-300 dark:hover:bg-gray-600'
                }`}
              >
                {signal}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Alerts */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-12">
        {loading && alerts.length === 0 ? (
          <div className="text-center py-12">
            <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
            <p className="mt-4 text-gray-500 dark:text-gray-400">Loading whale alerts...</p>
          </div>
        ) : error ? (
          <div className="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg p-6 text-center">
            <p className="text-red-600 dark:text-red-400">
              {error}
            </p>
            <p className="text-sm text-red-500 dark:text-red-400 mt-2">
              Make sure the backend is running and the database exists.
            </p>
            <button
              onClick={fetchAlerts}
              className="mt-4 px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700"
            >
              Retry
            </button>
          </div>
        ) : alerts.length === 0 ? (
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-12 text-center">
            <div className="text-6xl mb-4">🐋</div>
            <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-2">
              No whale alerts yet
            </h3>
            <p className="text-gray-500 dark:text-gray-400">
              Waiting for large transactions to be detected and analyzed...
            </p>
            <p className="text-sm text-gray-400 dark:text-gray-500 mt-4">
              The system monitors for transactions &gt; $100,000
            </p>
          </div>
        ) : (
          <div>
            <div className="mb-4 text-sm text-gray-500 dark:text-gray-400">
              Showing {alerts.length} whale alert{alerts.length !== 1 ? 's' : ''}
              {filter !== 'ALL' && ` (${filter})`}
            </div>
            {alerts.map((alert) => (
              <AlertCard key={alert.txHash} alert={alert} />
            ))}
          </div>
        )}
      </div>

      {/* Footer */}
      <footer className="bg-white dark:bg-gray-800 border-t border-gray-200 dark:border-gray-700">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="text-center text-sm text-gray-500 dark:text-gray-400">
            <p>
              Built with Temporal, OpenAI GPT-4, Next.js, and TypeScript
            </p>
            <p className="mt-2">
              <a
                href="https://github.com/yourusername/whale-pulse"
                className="text-blue-500 hover:text-blue-700"
              >
                View on GitHub
              </a>
              {' · '}
              <a
                href="/about"
                className="text-blue-500 hover:text-blue-700"
              >
                About
              </a>
            </p>
          </div>
        </div>
      </footer>
    </main>
  );
}
