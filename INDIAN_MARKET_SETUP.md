# Indian Market Trading Setup Guide

## 🇮🇳 Zerodha Kite API Configuration

Your Antigravity trading system is now configured for the **Indian stock market** (NSE/BSE) using **Zerodha Kite Connect API**.

---

## 📋 Prerequisites

### 1. Zerodha Account
- **Sign up**: https://zerodha.com/
- **Minimum capital**: ₹100 for testing
- **Account type**: Individual trading account

### 2. Kite Connect API Access
- **Developer portal**: https://developers.kite.trade/
- **Sign up for Kite Connect**: https://kite.trade/
- **Cost**: ₹2,000/month (includes unlimited API calls + market data)
- **Free alternative**: Use paper trading mode with yfinance for market data

---

## 🔑 Getting API Credentials

### Step 1: Create Kite Connect App

1. Go to https://developers.kite.trade/apps/
2. Click "Create new app"
3. Fill in details:
   - **App name**: Antigravity Trading Bot
   - **Redirect URL**: `http://localhost:8000/api/v1/zerodha/callback`
   - **Description**: AI-powered algorithmic trading system
4. Submit and wait for approval (usually instant)

### Step 2: Get API Credentials

Once approved, you'll receive:
- **API Key**: Your public API identifier
- **API Secret**: Your private secret key

### Step 3: Generate Access Token

Zerodha requires OAuth-style authentication:

1. User logs in via Zerodha's login page
2. Redirected back with a **request token**
3. Exchange request token for **access token**
4. Access token valid for the trading day

**Note**: Access tokens expire daily. You'll need to re-authenticate each day.

---

## ⚙️ Configuration

### Update `.env` file

```bash
# Zerodha Kite API
ZERODHA_API_KEY=your_api_key_here
ZERODHA_API_SECRET=your_api_secret_here

# Market Configuration
MARKET=INDIA
INITIAL_CAPITAL=100.00
TRADING_MODE=paper

# News API (for Indian market news)
NEWS_API_KEY=your_newsapi_key_here
```

---

## 🏦 Indian Market Specifics

### Market Hours (IST)
- **Pre-market**: 9:00 AM - 9:15 AM
- **Regular session**: 9:15 AM - 3:30 PM
- **Post-market**: 3:40 PM - 4:00 PM
- **Timezone**: Asia/Kolkata (IST)

### Trading Segments
- **NSE (National Stock Exchange)**: Primary exchange
- **BSE (Bombay Stock Exchange)**: Alternative exchange
- **NFO**: Futures & Options
- **CDS**: Currency derivatives

### Stock Symbol Format
- **NSE stocks**: `RELIANCE`, `TCS`, `INFY`, `HDFCBANK`
- **BSE stocks**: Same symbols, different exchange code
- **For yfinance**: Add `.NS` suffix (e.g., `RELIANCE.NS`, `TCS.NS`)

### Popular Indian Stocks
```python
NIFTY_50_STOCKS = [
    "RELIANCE",    # Reliance Industries
    "TCS",         # Tata Consultancy Services
    "HDFCBANK",    # HDFC Bank
    "INFY",        # Infosys
    "ICICIBANK",   # ICICI Bank
    "HINDUNILVR",  # Hindustan Unilever
    "ITC",         # ITC Limited
    "SBIN",        # State Bank of India
    "BHARTIARTL",  # Bharti Airtel
    "KOTAKBANK",   # Kotak Mahindra Bank
    # ... add more as needed
]
```

---

## 🔐 Authentication Flow

### First-time Setup

```python
from trading.zerodha_broker import get_zerodha_broker

# 1. Get broker instance
broker = get_zerodha_broker()

# 2. Get login URL
login_url = broker.get_login_url()
print(f"Login at: {login_url}")

# 3. User logs in and gets redirected with request_token
# Extract request_token from redirect URL

# 4. Generate session
session_data = broker.generate_session(request_token="YOUR_REQUEST_TOKEN")
access_token = session_data["access_token"]

# 5. Save access_token to .env for the day
# ZERODHA_ACCESS_TOKEN=your_access_token_here
```

### Daily Authentication

Since access tokens expire daily, you'll need to:
1. Run authentication flow each morning before market opens
2. Or implement automatic token refresh in the system

---

## 📊 Market Data Sources

### 1. Zerodha Kite (Recommended)
- **Included with API subscription**
- Real-time quotes
- Historical data
- Instrument master list
- WebSocket for live streaming

### 2. yfinance (Free Alternative)
- **No API key needed**
- 15-minute delayed data
- Good for backtesting
- Symbol format: `RELIANCE.NS`, `TCS.NS`

```python
import yfinance as yf

# Get Indian stock data
reliance = yf.Ticker("RELIANCE.NS")
data = reliance.history(period="1mo")
```

### 3. NSE India Website
- Free delayed data
- No API (requires web scraping)
- Use for reference only

---

## 💰 Order Types & Products

### Order Types
- **MARKET**: Execute at best available price
- **LIMIT**: Execute at specified price or better
- **SL (Stop Loss)**: Trigger order when price hits stop loss
- **SL-M (Stop Loss Market)**: Market order after stop loss trigger

### Product Types
- **MIS (Margin Intraday Square-off)**: Intraday trading with leverage
  - Must be squared off before 3:20 PM
  - Higher leverage (up to 5x)
  
- **CNC (Cash and Carry)**: Delivery trading
  - No leverage
  - Shares delivered to demat account
  
- **NRML (Normal)**: For F&O trading
  - Overnight positions allowed
  - Margin required

### Example Order

```python
from trading.zerodha_broker import get_zerodha_broker

broker = get_zerodha_broker()

# Buy 10 shares of Reliance (intraday)
order_id = broker.place_order(
    symbol="RELIANCE",
    exchange="NSE",
    transaction_type="BUY",
    quantity=10,
    order_type="MARKET",
    product="MIS"  # Intraday
)
```

---

## 📈 Risk Management (Indian Market)

### Regulatory Limits
- **Circuit Limits**: ±10% or ±20% daily price movement limits
- **Position Limits**: Varies by stock and segment
- **Margin Requirements**: SEBI-mandated margins for different products

### System Configuration
```python
# In config.py - already configured
MAX_POSITION_SIZE_PERCENT = 5.0      # Max 5% per stock
MAX_DAILY_LOSS_PERCENT = 2.0         # Max 2% daily loss
STOP_LOSS_PERCENT = 3.0              # 3% stop loss
TAKE_PROFIT_PERCENT = 5.0            # 5% take profit
```

---

## 🔔 Alerts for Indian Market

### SMS Alerts (Twilio)
- Works in India
- International SMS rates apply
- Alternative: Use Indian SMS gateway (e.g., MSG91, TextLocal)

### Email Alerts (SendGrid)
- Works globally
- Recommended for trade confirmations

### Telegram Bot
- **Highly recommended for India**
- Free and instant
- Works on mobile and desktop
- Better than SMS for most users

---

## 🧪 Testing Strategy

### Phase 1: Paper Trading (Recommended)
1. Use Zerodha's paper trading account (if available)
2. Or use yfinance data with simulated orders
3. Test for 30 days minimum
4. Validate all trading rules

### Phase 2: Small Capital
1. Start with ₹5,000 - ₹10,000
2. Trade only liquid stocks (NIFTY 50)
3. Monitor for 2-3 months
4. Gradually increase capital

### Phase 3: Scale Up
1. Increase to ₹50,000 - ₹1,00,000
2. Diversify across sectors
3. Add more stocks to portfolio
4. Optimize parameters

---

## 📚 Indian Market Resources

### Regulatory
- **SEBI**: https://www.sebi.gov.in/ (Securities regulator)
- **NSE**: https://www.nseindia.com/
- **BSE**: https://www.bseindia.com/

### News Sources
- Economic Times
- Moneycontrol
- Business Standard
- LiveMint
- CNBC TV18

### Learning
- **Zerodha Varsity**: https://zerodha.com/varsity/ (Free trading education)
- **NSE Academy**: https://www.nseindia.com/education

---

## ⚠️ Important Notes

> [!WARNING]
> **Pattern Day Trading**: India doesn't have PDT rules like the US. You can make unlimited intraday trades regardless of account size.

> [!CAUTION]
> **Tax Implications**: 
> - Short-term capital gains (< 1 year): 15%
> - Long-term capital gains (> 1 year): 10% above ₹1 lakh
> - Intraday profits: Taxed as business income (slab rate)
> - Maintain proper records for tax filing

> [!NOTE]
> **Kite Connect Cost**: ₹2,000/month. Consider this in your profitability calculations. Break-even requires covering this cost plus generating profit.

---

## 🚀 Quick Start

```bash
# 1. Update environment
cd e:\trading_project
copy .env.example .env
# Edit .env with Zerodha credentials

# 2. Start system
docker-compose up -d

# 3. Authenticate with Zerodha
# Visit the login URL and complete OAuth flow

# 4. Start trading
# System will monitor market 9:15 AM - 3:30 PM IST
```

---

## 🆘 Troubleshooting

### "Invalid API credentials"
- Verify API key and secret in `.env`
- Check if Kite Connect subscription is active
- Ensure app is approved on developer portal

### "Token expired"
- Access tokens expire daily
- Re-run authentication flow
- Consider implementing auto-refresh

### "Insufficient funds"
- Check account balance via broker.get_margins()
- Ensure funds are available in trading account
- Verify INITIAL_CAPITAL matches available funds

### "Order rejected"
- Check circuit limits (stock may have hit limit)
- Verify quantity and price
- Ensure market is open (9:15 AM - 3:30 PM IST)
- Check if stock is in ban list (F&O ban)

---

**Market**: 🇮🇳 India (NSE/BSE)  
**Broker**: Zerodha Kite Connect  
**Timezone**: Asia/Kolkata (IST)  
**Trading Hours**: 9:15 AM - 3:30 PM  
**Ready to trade!** 🚀
