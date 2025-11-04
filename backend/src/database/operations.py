"""
Database operations for Whale Pulse
"""
import aiosqlite
from typing import Optional, List
from .models import EnrichedTransaction, AIAnalysis, WalletLabel
import os


class Database:
    """Database operations wrapper"""

    def __init__(self, db_path: str):
        self.db_path = db_path

    async def store_transaction(
        self, transaction: EnrichedTransaction, analysis: AIAnalysis
    ) -> bool:
        """Store a whale transaction and its analysis"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                # Insert transaction
                await db.execute(
                    """
                    INSERT OR REPLACE INTO whale_transactions
                    (tx_hash, from_address, from_label, to_address, to_label,
                     amount, token, usd_value, timestamp, block_number)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        transaction.tx_hash,
                        transaction.from_address,
                        transaction.from_label,
                        transaction.to_address,
                        transaction.to_label,
                        transaction.amount,
                        transaction.token,
                        transaction.usd_value,
                        transaction.timestamp,
                        transaction.block_number,
                    ),
                )

                # Insert analysis
                await db.execute(
                    """
                    INSERT INTO ai_analysis
                    (tx_hash, classification, confidence, summary,
                     trading_signal, signal_confidence)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        transaction.tx_hash,
                        analysis.classification,
                        analysis.confidence,
                        analysis.summary,
                        analysis.trading_signal,
                        analysis.signal_confidence,
                    ),
                )

                await db.commit()
                return True
        except Exception as e:
            print(f"❌ Error storing transaction: {e}")
            return False

    async def get_wallet_label(self, address: str) -> Optional[WalletLabel]:
        """Get cached wallet label"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                async with db.execute(
                    "SELECT address, label, label_type FROM wallet_labels WHERE address = ?",
                    (address.lower(),),
                ) as cursor:
                    row = await cursor.fetchone()
                    if row:
                        return WalletLabel(
                            address=row[0], label=row[1], label_type=row[2]
                        )
            return None
        except Exception as e:
            print(f"❌ Error getting wallet label: {e}")
            return None

    async def cache_wallet_label(self, wallet_label: WalletLabel) -> bool:
        """Cache a wallet label"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute(
                    """
                    INSERT OR REPLACE INTO wallet_labels
                    (address, label, label_type, updated_at)
                    VALUES (?, ?, ?, strftime('%s', 'now'))
                    """,
                    (
                        wallet_label.address.lower(),
                        wallet_label.label,
                        wallet_label.label_type,
                    ),
                )
                await db.commit()
                return True
        except Exception as e:
            print(f"❌ Error caching wallet label: {e}")
            return False

    async def get_recent_alerts(self, limit: int = 50) -> List[dict]:
        """Get recent whale alerts"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                async with db.execute(
                    """
                    SELECT
                        wt.tx_hash, wt.from_address, wt.from_label,
                        wt.to_address, wt.to_label, wt.amount, wt.token,
                        wt.usd_value, wt.timestamp, wt.block_number,
                        aa.classification, aa.confidence, aa.summary,
                        aa.trading_signal, aa.signal_confidence, aa.analyzed_at
                    FROM whale_transactions wt
                    JOIN ai_analysis aa ON wt.tx_hash = aa.tx_hash
                    ORDER BY wt.timestamp DESC
                    LIMIT ?
                    """,
                    (limit,),
                ) as cursor:
                    rows = await cursor.fetchall()
                    return [
                        {
                            "tx_hash": row[0],
                            "from_address": row[1],
                            "from_label": row[2],
                            "to_address": row[3],
                            "to_label": row[4],
                            "amount": row[5],
                            "token": row[6],
                            "usd_value": row[7],
                            "timestamp": row[8],
                            "block_number": row[9],
                            "classification": row[10],
                            "confidence": row[11],
                            "summary": row[12],
                            "trading_signal": row[13],
                            "signal_confidence": row[14],
                            "analyzed_at": row[15],
                        }
                        for row in rows
                    ]
        except Exception as e:
            print(f"❌ Error getting recent alerts: {e}")
            return []

    async def transaction_exists(self, tx_hash: str) -> bool:
        """Check if a transaction already exists"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                async with db.execute(
                    "SELECT 1 FROM whale_transactions WHERE tx_hash = ?", (tx_hash,)
                ) as cursor:
                    row = await cursor.fetchone()
                    return row is not None
        except Exception as e:
            print(f"❌ Error checking transaction existence: {e}")
            return False
