# Quick Start Guide - Antigravity Trading System

## 🚀 Get Started in 5 Minutes

### Step 1: Configure Environment

```bash
cd e:\trading_project
copy .env.example .env
```

Edit `.env` and add your API keys (minimum required):

```env
# Alpaca (Paper Trading - FREE)
# Sign up at: https://alpaca.markets/
ALPACA_API_KEY=your_key_here
ALPACA_SECRET_KEY=your_secret_here

# NewsAPI (FREE tier: 100 requests/day)
# Get key at: https://newsapi.org/
NEWS_API_KEY=your_key_here

# Optional but recommended for alerts
SENDGRID_API_KEY=your_key_here
ALERT_EMAIL_TO=your_email@example.com
```

### Step 2: Start the System

```bash
# Start all services (PostgreSQL, Redis, Backend, Celery)
docker-compose up -d

# View logs
docker-compose logs -f backend
```

### Step 3: Verify System is Running

Open your browser:
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **Celery Monitor**: http://localhost:5555

Or use curl:
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "services": {
    "database": "up",
    "redis": "up"
  }
}
```

---

## 📊 System Status

**Current Phase**: Foundation Complete ✅  
**Trading Mode**: Paper (Safe Testing)  
**Initial Capital**: $100  
**Market**: US Stocks

---

## 🔧 Useful Commands

### Docker Management

```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f backend
docker-compose logs -f celery_worker

# Restart a service
docker-compose restart backend

# Rebuild after code changes
docker-compose up -d --build
```

### Database Access

```bash
# Connect to PostgreSQL
docker exec -it antigravity_postgres psql -U antigravity -d antigravity_trading

# Inside PostgreSQL:
\dt                    # List tables
\d+ table_name        # Describe table
SELECT * FROM ...     # Query data
```

### Redis Access

```bash
# Connect to Redis
docker exec -it antigravity_redis redis-cli -a trading_redis_pass

# Inside Redis:
PING                  # Test connection
KEYS *                # List all keys
GET key_name          # Get value
```

---

## 📁 Project Structure

```
backend/
├── main.py              # FastAPI application entry
├── config.py            # Configuration & trading rules
├── database.py          # Database & Redis setup
├── requirements.txt     # Python dependencies
│
├── api/                 # REST API endpoints (TODO)
├── data_ingestion/      # News & market data (TODO)
├── ml/                  # AI sentiment analysis (TODO)
├── trading/             # Trading engine (TODO)
├── alerts/              # Notification system (TODO)
├── tasks/               # Background jobs (TODO)
└── models/              # Database models (TODO)
```

---

## 🎯 Next Development Steps

1. **Phase 2**: Data Ingestion
   - News API integration
   - Market data fetcher
   - Social media sentiment

2. **Phase 3**: AI/ML
   - FinBERT sentiment analyzer
   - Technical indicators
   - Signal generation

3. **Phase 4**: Trading Engine
   - Alpaca broker integration
   - Order execution
   - Risk management

---

## ⚠️ Important Notes

- **Paper Trading Only**: System is configured for safe testing
- **No Real Money**: $100 is virtual capital in paper account
- **API Keys Required**: System won't work without Alpaca + NewsAPI keys
- **Development Mode**: Hot reload enabled for fast iteration

---

## 🆘 Troubleshooting

### Services won't start

```bash
# Check if ports are in use
netstat -ano | findstr :5432
netstat -ano | findstr :6379
netstat -ano | findstr :8000

# Force recreate
docker-compose down -v
docker-compose up -d --force-recreate
```

### Database connection failed

```bash
# Check PostgreSQL is running
docker ps | findstr postgres

# View PostgreSQL logs
docker-compose logs postgres
```

### Import errors in Python

```bash
# Rebuild backend container
docker-compose build backend
docker-compose up -d backend
```

---

## 📚 Documentation

- **Full Specification**: [antigravity_trading_doc.md](file:///e:/trading_project/antigravity_trading_doc.md)
- **Implementation Plan**: [implementation_plan.md](file:///C:/Users/USER/.gemini/antigravity/brain/663feeb7-dd0e-4c90-a154-5dbb5af3a59f/implementation_plan.md)
- **Phase 1 Walkthrough**: [walkthrough.md](file:///C:/Users/USER/.gemini/antigravity/brain/663feeb7-dd0e-4c90-a154-5dbb5af3a59f/walkthrough.md)
- **API Docs**: http://localhost:8000/docs (when running)

---

**Ready to build Phase 2!** 🚀
