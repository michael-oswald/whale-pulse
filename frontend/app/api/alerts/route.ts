import { NextResponse } from 'next/server';
import sqlite3 from 'sqlite3';
import { open } from 'sqlite';
import path from 'path';

// This would normally come from environment variables
const DB_PATH = process.env.DATABASE_PATH || path.join(process.cwd(), '../../backend/whale_pulse.db');

async function getDatabase() {
  return open({
    filename: DB_PATH,
    driver: sqlite3.Database
  });
}

export async function GET(request: Request) {
  try {
    const { searchParams } = new URL(request.url);
    const limit = parseInt(searchParams.get('limit') || '50');
    const signal = searchParams.get('signal'); // Filter by trading signal

    const db = await getDatabase();

    let query = `
      SELECT
        wt.tx_hash, wt.from_address, wt.from_label,
        wt.to_address, wt.to_label, wt.amount, wt.token,
        wt.usd_value, wt.timestamp, wt.block_number,
        aa.classification, aa.confidence, aa.summary,
        aa.trading_signal, aa.signal_confidence, aa.analyzed_at
      FROM whale_transactions wt
      JOIN ai_analysis aa ON wt.tx_hash = aa.tx_hash
    `;

    const params: any[] = [];

    if (signal && ['BULLISH', 'BEARISH', 'NEUTRAL'].includes(signal.toUpperCase())) {
      query += ' WHERE aa.trading_signal = ?';
      params.push(signal.toUpperCase());
    }

    query += ' ORDER BY wt.timestamp DESC LIMIT ?';
    params.push(limit);

    const alerts = await db.all(query, params);

    await db.close();

    return NextResponse.json({
      success: true,
      count: alerts.length,
      alerts: alerts.map(alert => ({
        txHash: alert.tx_hash,
        from: {
          address: alert.from_address,
          label: alert.from_label
        },
        to: {
          address: alert.to_address,
          label: alert.to_label
        },
        amount: alert.amount,
        token: alert.token,
        usdValue: alert.usd_value,
        timestamp: alert.timestamp,
        blockNumber: alert.block_number,
        analysis: {
          classification: alert.classification,
          confidence: alert.confidence,
          summary: alert.summary,
          tradingSignal: alert.trading_signal,
          signalConfidence: alert.signal_confidence,
          analyzedAt: alert.analyzed_at
        }
      }))
    });
  } catch (error: any) {
    console.error('Error fetching alerts:', error);
    return NextResponse.json(
      {
        success: false,
        error: 'Failed to fetch alerts',
        message: error.message
      },
      { status: 500 }
    );
  }
}
