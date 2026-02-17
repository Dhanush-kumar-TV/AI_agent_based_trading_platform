# Antigravity AI Trading System

An autonomous algorithmic trading system powered by AI sentiment analysis, real-time news monitoring, and automated trade execution.

## 🚀 Features

- **AI-Powered Sentiment Analysis**: FinBERT-based analysis of financial news and social media
- **Real-Time Market Monitoring**: Continuous data ingestion from multiple sources
- **Automated Trading**: Intelligent signal generation and execution via Alpaca API
- **Risk Management**: Built-in stop-loss, position sizing, and circuit breakers
- **Multi-Channel Alerts**: SMS, Email, Push notifications, and Telegram
- **Professional Dashboard**: Real-time portfolio tracking and performance metrics

## 📋 Prerequisites

- Python 3.11+
- Node.js 20+
- Docker & Docker Compose
- PostgreSQL 15+ (via Docker)
- Redis 7.0+ (via Docker)

## 🛠️ Technology Stack

### Backend
- **Framework**: FastAPI (Python)
- **AI/ML**: Hugging Face Transformers (FinBERT), scikit-learn
- **Technical Analysis**: TA-Lib, pandas-ta
- **Database**: PostgreSQL 15 + TimescaleDB
- **Cache**: Redis 7.0
- **Task Queue**: Celery + Redis
- **Broker API**: Zerodha Kite Connect (Indian Market)

### Frontend
- **Framework**: Next.js 14 + React 18
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **Charts**: TradingView Lightweight Charts
- **State Management**: Zustand
- **Real-time**: Socket.io

## 📁 Project Structure

```
trading_project/
├── backend/                    # Python FastAPI backend
│   ├── api/                   # API routes
│   ├── data_ingestion/        # News, market data, social media
│   ├── ml/                    # AI/ML models and signal generation
│   ├── trading/               # Trading engine and risk management
│   ├── alerts/                # Multi-channel notification system
│   ├── tasks/                 # Celery background tasks
│   ├── models/                # Database models
│   ├── tests/                 # Unit and integration tests
│   ├── main.py               # FastAPI application entry
│   ├── config.py             # Configuration management
│   └── requirements.txt      # Python dependencies
├── frontend/                  # Next.js React frontend
│   ├── app/                  # Next.js app directory
│   ├── components/           # React components
│   ├── hooks/                # Custom React hooks
│   ├── store/                # Zustand state management
│   ├── lib/                  # Utilities and API client
│   └── package.json          # Node dependencies
├── docker-compose.yml        # Docker services configuration
├── .env.example             # Environment variables template
└── README.md                # This file
```

## 🚀 Quick Start

### 1. Clone and Setup

```bash
cd e:\trading_project
```

### 2. Environment Configuration

Copy the example environment file and configure your API keys:

```bash
copy .env.example .env
```

Edit `.env` and add your API keys:
- Zerodha Kite API keys (Indian market broker)
- NewsAPI.org key
- Twilio credentials (for SMS alerts)
- SendGrid API key (for email alerts)

**For Indian Market Setup**: See [INDIAN_MARKET_SETUP.md](file:///e:/trading_project/INDIAN_MARKET_SETUP.md) for detailed Zerodha configuration.

### 3. Start Backend Services

```bash
# Start PostgreSQL, Redis, and backend
docker-compose up -d

# Install Python dependencies
cd backend
pip install -r requirements.txt

# Run database migrations
python -m alembic upgrade head

# Start FastAPI server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Start Frontend

```bash
cd frontend
npm install
npm run dev
```

Access the dashboard at `http://localhost:3000`

## 📊 Trading Rules & Risk Management

### Position Sizing
- **Max Position Size**: 5% of portfolio per stock
- **Max Daily Loss**: 2% of total portfolio
- **Stop Loss**: Mandatory 3% on all positions
- **Take Profit**: Automatic at 5% gain

### Signal Thresholds
- **Strong Buy**: Sentiment ≥ 0.75
- **Buy**: Sentiment 0.50 - 0.74
- **Hold**: Sentiment 0.25 - 0.49
- **Sell**: Sentiment 0.00 - 0.24
- **Strong Sell**: Sentiment < 0.00

### Volatility Response
- **High Volatility (VIX > 30)**: Reduce positions by 50%
- **Extreme Volatility (VIX > 40)**: Cease new positions
- **Low Volatility (VIX < 15)**: Standard operation

## 🔧 Configuration

### Trading Parameters

Edit `backend/config.py` to adjust:
- Risk tolerance levels
- Position sizing rules
- Signal generation parameters
- Alert preferences
- Market hours and trading windows

## 📈 Performance Targets

- **Win Rate**: 55-70%
- **Annual Return**: 25-60% (depending on risk profile)
- **Sharpe Ratio**: > 1.5
- **Max Drawdown**: < 15%
- **Data Latency**: < 100ms
- **Trade Execution**: < 500ms

## 🔔 Alert System

Alerts are sent via multiple channels:
- **Email**: All trade confirmations and daily summaries
- **SMS**: Critical alerts (stop-loss, daily limits)
- **Push Notifications**: Real-time trade updates
- **Telegram**: Optional bot integration
- **Dashboard**: Live updates via WebSocket

## 🧪 Testing

### Run Backend Tests
```bash
cd backend
pytest tests/ -v
```

### Run Frontend Tests
```bash
cd frontend
npm test
```

### Paper Trading
The system starts in paper trading mode by default. Monitor performance for at least 30 days before considering live trading.

## 📚 API Documentation

Once the backend is running, access:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## ⚠️ Important Disclaimers

- **Risk Warning**: Trading involves substantial risk of loss. Past performance does not guarantee future results.
- **Regulatory Compliance**: Ensure compliance with all securities laws in your jurisdiction.
- **Capital Requirements**: Only invest capital you can afford to lose.
- **Pattern Day Trading**: US accounts under $25,000 are limited to 3 day trades per 5 trading days.

## 🤝 Contributing

This is a personal trading system. Modifications should be thoroughly backtested before deployment.

## 📄 License

Private Use Only - Not for Distribution

## 📞 Support

For issues or questions, refer to the documentation in `DEPLOYMENT.md` and the comprehensive specification in `antigravity_trading_doc.md`.

---

**Version**: 1.0  
**Last Updated**: January 24, 2026  
**Status**: Active Development
