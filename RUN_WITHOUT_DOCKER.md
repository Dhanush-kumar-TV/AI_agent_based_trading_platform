# Quick Start - Run Without Docker

## 🚀 Running the Trading System (Simplified)

Since Docker setup can be complex, here's how to run the system directly on Windows:

### Step 1: Install Python Dependencies

```bash
cd e:\trading_project\backend
pip install -r requirements.txt
```

This will install all required packages including:
- FastAPI, yfinance, requests, pandas
- All trading and data analysis libraries

### Step 2: Create Environment File

Copy the example and add minimal configuration:

```bash
copy .env.example .env
```

Edit `.env` and set:
```
MARKET=INDIA
INITIAL_CAPITAL=10000.00
TRADING_MODE=paper
```

### Step 3: Run Tests

#### Test 1: Check NSE Data (Quick Test)
```bash
cd e:\trading_project\backend
python test_nse_data.py
```

**Expected Output**:
- Market status
- NIFTY 50 index value
- Stock quotes for RELIANCE, TCS, INFY
- Top gainers/losers

#### Test 2: Manual Paper Trading
```bash
python test_paper_trading.py
```

**What You Can Do**:
- View portfolio
- Buy stocks (uses real NSE prices)
- Sell stocks
- Track P&L

#### Test 3: Run Sample Automated Trading
```bash
python run_7day_test.py
```

**What Happens**:
- Creates account with ₹10,000
- Waits for market open (9:15 AM IST)
- Scans stocks and executes trades
- Shows daily summary

---

## ⚠️ Current Limitations (Without Docker)

**What Works**:
- ✅ NSE data fetching
- ✅ Paper trading
- ✅ Portfolio management
- ✅ Automated trading logic

**What Needs Docker** (Optional for now):
- ❌ PostgreSQL database (using in-memory for now)
- ❌ Redis caching (not critical for testing)
- ❌ Celery background tasks (not needed yet)

---

## 🎯 Recommended: Start Simple

### Option 1: Test NSE Data First
```bash
cd e:\trading_project\backend
python -c "from data_ingestion.market_data import get_market_data_fetcher; fetcher = get_market_data_fetcher(); print(fetcher.get_quote('RELIANCE'))"
```

### Option 2: Quick Portfolio Test
```bash
python -c "from trading.paper_trading import *; print('Paper trading ready!')"
```

---

## 🐳 Docker Setup (For Later)

If you want to set up Docker properly:

1. **Install Docker Desktop** for Windows
2. **Start Docker Desktop**
3. **Run**: `docker-compose up -d`

But for now, you can test everything without Docker!

---

## 📞 Quick Commands

### Install Dependencies
```bash
pip install fastapi uvicorn sqlalchemy psycopg2-binary redis celery yfinance requests pandas transformers scikit-learn
```

### Test Market Data
```bash
python test_nse_data.py
```

### Start Paper Trading
```bash
python test_paper_trading.py
```

---

**Status**: Ready to test without Docker!  
**Next**: Run `python test_nse_data.py` to verify NSE connection
