"""
Database schema for Whale Pulse
"""

SCHEMA_SQL = """
-- Main transactions table
CREATE TABLE IF NOT EXISTS whale_transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tx_hash VARCHAR(66) UNIQUE NOT NULL,
    from_address VARCHAR(42) NOT NULL,
    from_label VARCHAR(100),
    to_address VARCHAR(42) NOT NULL,
    to_label VARCHAR(100),
    amount TEXT NOT NULL,
    token VARCHAR(20) NOT NULL,
    usd_value REAL NOT NULL,
    timestamp INTEGER NOT NULL,
    block_number INTEGER NOT NULL,
    created_at INTEGER DEFAULT (strftime('%s', 'now'))
);

-- AI analysis results
CREATE TABLE IF NOT EXISTS ai_analysis (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tx_hash VARCHAR(66) NOT NULL,
    classification VARCHAR(30) NOT NULL,
    confidence VARCHAR(10) NOT NULL,
    summary TEXT NOT NULL,
    trading_signal VARCHAR(10) NOT NULL,
    signal_confidence VARCHAR(10) NOT NULL,
    analyzed_at INTEGER DEFAULT (strftime('%s', 'now')),
    FOREIGN KEY (tx_hash) REFERENCES whale_transactions(tx_hash)
);

-- Address labels cache
CREATE TABLE IF NOT EXISTS wallet_labels (
    address VARCHAR(42) PRIMARY KEY,
    label VARCHAR(100) NOT NULL,
    label_type VARCHAR(30) NOT NULL,
    updated_at INTEGER DEFAULT (strftime('%s', 'now'))
);

-- Performance indexes
CREATE INDEX IF NOT EXISTS idx_timestamp ON whale_transactions(timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_usd_value ON whale_transactions(usd_value DESC);
CREATE INDEX IF NOT EXISTS idx_trading_signal ON ai_analysis(trading_signal);
CREATE INDEX IF NOT EXISTS idx_tx_hash_analysis ON ai_analysis(tx_hash);
"""


async def initialize_database(db_path: str):
    """Initialize the database with the schema"""
    import aiosqlite

    async with aiosqlite.connect(db_path) as db:
        await db.executescript(SCHEMA_SQL)
        await db.commit()
        print(f"✅ Database initialized at {db_path}")
