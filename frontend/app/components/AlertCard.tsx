'use client';

import React from 'react';

interface Alert {
  txHash: string;
  from: {
    address: string;
    label: string | null;
  };
  to: {
    address: string;
    label: string | null;
  };
  amount: string;
  token: string;
  usdValue: number;
  timestamp: number;
  blockNumber: number;
  analysis: {
    classification: string;
    confidence: string;
    summary: string;
    tradingSignal: string;
    signalConfidence: string;
    analyzedAt: number;
  };
}

const getSignalColor = (signal: string) => {
  switch (signal) {
    case 'BULLISH':
      return 'bg-green-500';
    case 'BEARISH':
      return 'bg-red-500';
    default:
      return 'bg-gray-500';
  }
};

const getSignalIcon = (signal: string) => {
  switch (signal) {
    case 'BULLISH':
      return '🟢';
    case 'BEARISH':
      return '🔴';
    default:
      return '⚪';
  }
};

const formatAddress = (address: string) => {
  return `${address.slice(0, 6)}...${address.slice(-4)}`;
};

const formatTimestamp = (timestamp: number) => {
  const now = Date.now() / 1000;
  const diff = now - timestamp;

  if (diff < 60) return 'Just now';
  if (diff < 3600) return `${Math.floor(diff / 60)} minutes ago`;
  if (diff < 86400) return `${Math.floor(diff / 3600)} hours ago`;
  return `${Math.floor(diff / 86400)} days ago`;
};

export default function AlertCard({ alert }: { alert: Alert }) {
  return (
    <div className="bg-white dark:bg-gray-800 rounded-lg shadow-md p-6 mb-4 hover:shadow-lg transition-shadow">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center space-x-2">
          <span className="text-2xl">{getSignalIcon(alert.analysis.tradingSignal)}</span>
          <span className={`px-3 py-1 rounded-full text-white text-sm font-semibold ${getSignalColor(alert.analysis.tradingSignal)}`}>
            {alert.analysis.tradingSignal}
          </span>
          <span className="text-sm text-gray-500 dark:text-gray-400">
            {formatTimestamp(alert.timestamp)}
          </span>
        </div>
        <span className="text-xs text-gray-400">
          {alert.analysis.signalConfidence} confidence
        </span>
      </div>

      {/* Amount */}
      <div className="mb-4">
        <div className="text-3xl font-bold text-gray-900 dark:text-white">
          ${alert.usdValue.toLocaleString()}
        </div>
        <div className="text-sm text-gray-500 dark:text-gray-400">
          {parseFloat(alert.amount) / 1e18} {alert.token}
        </div>
      </div>

      {/* From/To */}
      <div className="mb-4 space-y-2">
        <div className="flex items-center justify-between">
          <span className="text-sm text-gray-500">From:</span>
          <span className="text-sm font-medium text-gray-900 dark:text-white">
            {alert.from.label || formatAddress(alert.from.address)}
          </span>
        </div>
        <div className="flex items-center justify-center text-gray-400">
          ↓
        </div>
        <div className="flex items-center justify-between">
          <span className="text-sm text-gray-500">To:</span>
          <span className="text-sm font-medium text-gray-900 dark:text-white">
            {alert.to.label || formatAddress(alert.to.address)}
          </span>
        </div>
      </div>

      {/* Summary */}
      <div className="mb-4 p-4 bg-gray-50 dark:bg-gray-700 rounded-lg">
        <p className="text-sm text-gray-700 dark:text-gray-300">
          {alert.analysis.summary}
        </p>
      </div>

      {/* Footer */}
      <div className="flex items-center justify-between text-xs text-gray-500">
        <div className="flex items-center space-x-4">
          <span className="px-2 py-1 bg-gray-100 dark:bg-gray-700 rounded">
            {alert.analysis.classification}
          </span>
          <span>Block {alert.blockNumber.toLocaleString()}</span>
        </div>
        <a
          href={`https://etherscan.io/tx/${alert.txHash}`}
          target="_blank"
          rel="noopener noreferrer"
          className="text-blue-500 hover:text-blue-700 font-medium"
        >
          View on Etherscan →
        </a>
      </div>
    </div>
  );
}
