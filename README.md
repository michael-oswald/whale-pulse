# 🐋 Whale Pulse - AI-Powered Crypto Whale Tracker

Real-time Ethereum whale transaction monitoring with AI-powered classification and trading signal generation.

![Whale Pulse Banner](https://via.placeholder.com/1200x300/0066cc/ffffff?text=Whale+Pulse+-+AI+Whale+Tracker)

## 🎯 Overview

**Whale Pulse** monitors the Ethereum blockchain for large transactions (>$100K), uses GPT-4 to classify and analyze them, and generates actionable trading signals. Built with Temporal for reliable workflow orchestration.

### Key Features

- 🔍 **Real-time monitoring** - Tracks large transactions (>$100K) on Ethereum
- 🤖 **AI-powered classification** - GPT-4 categorizes transaction types
- 📊 **Trading signal generation** - Bullish/bearish/neutral signals with confidence scores
- 💪 **Production-ready workflows** - Temporal ensures reliable execution with automatic retries
- 🎨 **Clean dashboard UI** - Next.js dashboard with real-time updates
- 🚀 **Fast and scalable** - Sub-second latency from detection to classification

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      User Interface                          │
│                  (Next.js Dashboard)                         │
└──────────────────────┬──────────────────────────────────────┘
                       │ REST API
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                   SQLite Database                            │
│  - whale_transactions                                        │
│  - ai_analysis                                               │
│  - wallet_labels                                             │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                Temporal Workflows                            │
│                                                              │
│  WhaleMonitorWorkflow (runs every 5 minutes):               │
│    1. fetch_large_transactions()                            │
│    2. enrich_transaction()                                  │
│    3. analyze_with_ai()                                     │
│    4. store_alert()                                         │
└──────────────────────┬──────────────────────────────────────┘
                       │
        ┌──────────────┴────────────────┐
        ▼                               ▼
┌────────────────┐            ┌──────────────────┐
│ Etherscan API  │            │   OpenAI API     │
│ - Blockchain   │            │   - GPT-4o-mini  │
│ - Prices       │            │   - Classification│
└────────────────┘            └──────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Temporal CLI installed
- Etherscan API key ([get one free](https://etherscan.io/apis))
- OpenAI API key ([sign up](https://platform.openai.com/))

### Installation

1. **Clone the repository**

```bash
git clone https://github.com/yourusername/whale-pulse.git
cd whale-pulse
```

2. **Setup Backend**

```bash
cd backend

# Install Python dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env and add your API keys:
# - ETHERSCAN_API_KEY=your_key_here
# - OPENAI_API_KEY=your_key_here
```

3. **Setup Frontend**

```bash
cd ../frontend

# Install Node dependencies
npm install
```

### Running the Application

**Terminal 1: Start Temporal Server**

```bash
temporal server start-dev
```

This starts Temporal on `localhost:7233` with Web UI at `localhost:8233`.

**Terminal 2: Start Temporal Worker**

```bash
cd backend
python -m src.worker
```

This starts the worker that executes workflows and activities.

**Terminal 3: Start Scheduled Workflow**

```bash
cd backend
python run_workflow.py
```

This schedules the whale monitoring workflow to run every 5 minutes.

**Terminal 4: Start Frontend**

```bash
cd frontend
npm run dev
```

This starts the Next.js dashboard at `http://localhost:3000`.

## 📖 Usage

### Viewing Whale Alerts

1. Open `http://localhost:3000` in your browser
2. View real-time whale alerts with AI analysis
3. Filter by trading signal (Bullish/Bearish/Neutral)
4. Click "View on Etherscan" to see transaction details

### Testing with a Single Transaction

Process a specific transaction for testing:

```bash
cd backend
python test_transaction.py 0xYOUR_TX_HASH_HERE
```

This will:
1. Fetch transaction details
2. Enrich with labels
3. Analyze with AI
4. Store in database

### Monitoring Workflows

Visit the Temporal Web UI at `http://localhost:8233` to:
- View workflow executions
- See activity logs
- Monitor success/failure rates
- Debug any issues

## 🧠 How It Works

### Transaction Classification

GPT-4 classifies transactions into:

1. **EXCHANGE_WITHDRAWAL** - Funds leaving exchange (typically accumulation)
2. **EXCHANGE_DEPOSIT** - Funds entering exchange (potential sell signal)
3. **DEFI_INTERACTION** - DeFi protocol usage (neutral)
4. **WHALE_TRANSFER** - Large wallet-to-wallet transfers
5. **UNKNOWN** - Cannot determine type

### Trading Signals

- **BULLISH** 🟢 - Accumulation signal (e.g., exchange withdrawal)
- **BEARISH** 🔴 - Distribution signal (e.g., exchange deposit)
- **NEUTRAL** ⚪ - No clear trading implication

Each signal includes a confidence level (low/medium/high).

### AI Analysis Example

```
Input:
FROM: Binance Hot Wallet
TO: Unknown Wallet
AMOUNT: $2.3M USDC

Output:
Classification: EXCHANGE_WITHDRAWAL
Trading Signal: BULLISH (Medium confidence)
Summary: "Large holder withdrew $2.3M USDC from Binance to private
         wallet. This pattern typically indicates accumulation."
```

## 🛠️ Tech Stack

### Backend
- **Python 3.11** - Core language
- **Temporal** - Workflow orchestration
- **OpenAI GPT-4o-mini** - AI classification
- **SQLite** - Database (MVP)
- **Etherscan API** - Blockchain data

### Frontend
- **Next.js 14** - React framework
- **TypeScript** - Type safety
- **Tailwind CSS** - Styling
- **Vercel** - Deployment platform

## 📊 Database Schema

### whale_transactions
Stores detected large transactions

| Column | Type | Description |
|--------|------|-------------|
| tx_hash | VARCHAR(66) | Transaction hash (unique) |
| from_address | VARCHAR(42) | Sender address |
| from_label | VARCHAR(100) | Sender label (if known) |
| to_address | VARCHAR(42) | Recipient address |
| to_label | VARCHAR(100) | Recipient label (if known) |
| amount | TEXT | Amount in wei |
| token | VARCHAR(20) | Token symbol |
| usd_value | REAL | USD value |
| timestamp | INTEGER | Block timestamp |
| block_number | INTEGER | Block number |

### ai_analysis
Stores AI analysis results

| Column | Type | Description |
|--------|------|-------------|
| tx_hash | VARCHAR(66) | Related transaction |
| classification | VARCHAR(30) | Transaction type |
| confidence | VARCHAR(10) | Classification confidence |
| summary | TEXT | AI-generated summary |
| trading_signal | VARCHAR(10) | BULLISH/BEARISH/NEUTRAL |
| signal_confidence | VARCHAR(10) | Signal confidence |

### wallet_labels
Caches address labels

| Column | Type | Description |
|--------|------|-------------|
| address | VARCHAR(42) | Wallet address |
| label | VARCHAR(100) | Human-readable label |
| label_type | VARCHAR(30) | Type (exchange, whale, etc.) |

## 🔧 Configuration

Edit `backend/.env`:

```bash
# API Keys
ETHERSCAN_API_KEY=your_etherscan_api_key
OPENAI_API_KEY=your_openai_api_key

# Database
DATABASE_PATH=./whale_pulse.db

# Temporal
TEMPORAL_ADDRESS=localhost:7233
TEMPORAL_NAMESPACE=default
TEMPORAL_TASK_QUEUE=whale-monitor

# Application Settings
TRANSACTION_THRESHOLD_USD=100000
POLL_INTERVAL_MINUTES=5
```

## 💰 Cost Analysis

### Development
- **Time**: 12-16 hours
- **Money**: $0 (free tiers)

### Operating Costs
- **Etherscan API**: $0 (free tier, 5 req/sec)
- **OpenAI API**: ~$0.10-1.00/month (GPT-4o-mini is very cheap)
- **Hosting**: $0 (run locally) or $20-50/month (cloud)

### Per Transaction Costs
- GPT-4o-mini: ~$0.0001 per transaction
- 1,000 transactions = $0.10
- Very affordable for a portfolio project!

## 🚧 Limitations (MVP)

This is an MVP built in 2 weekends. Known limitations:

1. **Simplified transaction fetching** - Uses basic Etherscan queries (not real-time websockets)
2. **Single chain only** - Ethereum only (no Polygon, BSC, etc.)
3. **No historical backtesting** - Doesn't validate signal accuracy
4. **Basic address labeling** - Limited known address database
5. **Local deployment** - Not production-ready for scale

These are intentional trade-offs for rapid development. See "Future Enhancements" below.

## 🔮 Future Enhancements

Ideas for V2 (not building now):

- [ ] Multi-chain support (Polygon, BSC, Solana)
- [ ] Historical backtesting of signals
- [ ] Email/SMS alert system
- [ ] Pattern detection (recurring whale behavior)
- [ ] Real-time websocket monitoring
- [ ] Mobile app (iOS/Android)
- [ ] Premium tier with instant alerts
- [ ] API for developers
- [ ] Machine learning signal validation

## 📝 Project Structure

```
whale-pulse/
├── backend/
│   ├── src/
│   │   ├── activities/
│   │   │   ├── blockchain_monitor.py   # Fetch transactions
│   │   │   ├── enrichment.py           # Add labels, USD values
│   │   │   ├── ai_analysis.py          # GPT-4 classification
│   │   │   └── storage.py              # Database operations
│   │   ├── workflows/
│   │   │   └── whale_monitor.py        # Main workflow
│   │   ├── database/
│   │   │   ├── schema.py               # Database schema
│   │   │   ├── models.py               # Pydantic models
│   │   │   └── operations.py           # Database operations
│   │   ├── utils/
│   │   │   └── config.py               # Configuration
│   │   └── worker.py                   # Temporal worker
│   ├── requirements.txt
│   ├── run_workflow.py                 # Start scheduled workflow
│   └── test_transaction.py             # Test single transaction
├── frontend/
│   ├── app/
│   │   ├── api/
│   │   │   └── alerts/
│   │   │       └── route.ts            # API endpoint
│   │   ├── components/
│   │   │   └── AlertCard.tsx           # Alert component
│   │   ├── page.tsx                    # Main dashboard
│   │   ├── layout.tsx                  # App layout
│   │   └── globals.css                 # Global styles
│   ├── package.json
│   └── tsconfig.json
└── README.md
```

## 🧪 Testing

### Test the Worker

```bash
cd backend
python -m src.worker
```

Should see:
```
🚀 Starting Whale Pulse Worker...
📊 Initializing database...
✅ Database initialized
🔌 Connecting to Temporal...
✅ Connected to Temporal
👷 Worker started on task queue: whale-monitor
🐋 Whale Pulse is ready to monitor blockchain!
```

### Test a Single Transaction

```bash
cd backend
python test_transaction.py 0x123abc...
```

### Test the Frontend

1. Start the frontend: `npm run dev`
2. Open `http://localhost:3000`
3. Should see the dashboard (may show "No alerts yet" if no data)

## 🐛 Troubleshooting

### Temporal Connection Failed

**Error**: `Failed to connect to Temporal`

**Solution**: Make sure Temporal is running:
```bash
temporal server start-dev
```

### Database Not Found

**Error**: `no such table: whale_transactions`

**Solution**: The database is auto-initialized when the worker starts. Restart the worker:
```bash
python -m src.worker
```

### API Key Errors

**Error**: `Invalid API key`

**Solution**: Check your `.env` file has valid keys:
```bash
cat backend/.env
```

### No Transactions Appearing

This is normal for MVP! The simplified transaction fetching may not detect many transactions. To test:

1. Use `test_transaction.py` with a real transaction hash
2. Manually insert test data
3. Wait for the next major whale transaction (could be hours/days)

## 🤝 Contributing

This is a portfolio project, but contributions are welcome!

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- **Temporal** - For amazing workflow orchestration
- **OpenAI** - For GPT-4 API
- **Etherscan** - For blockchain data API
- **Next.js** - For the frontend framework

## 📧 Contact

**Your Name** - [@yourtwitter](https://twitter.com/yourtwitter)

**Project Link**: [https://github.com/yourusername/whale-pulse](https://github.com/yourusername/whale-pulse)

---

**Built with ❤️ for the crypto and AI community**

*This is a portfolio/demo project. Not financial advice. Use at your own risk.*
