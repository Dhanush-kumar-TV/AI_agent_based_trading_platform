# Paper Trading System - Manual Testing Guide

## 🎯 Overview

The paper trading system allows you to test trading strategies with **virtual money** before risking real capital. Track positions, calculate P&L, and analyze portfolio performance.

---

## 💰 Features

### ✅ Account Management
- Create paper trading accounts with virtual money
- Add/withdraw funds
- Track balance and portfolio value

### ✅ Trading Operations
- **Buy stocks** - Open or add to positions
- **Sell stocks** - Close or reduce positions
- **Market price** - Use real-time NSE prices
- **Custom price** - Specify your own price for testing

### ✅ Position Tracking
- Current holdings
- Average purchase price
- Current market value
- Unrealized P&L (open positions)
- Realized P&L (closed trades)

### ✅ Portfolio Analysis
- Total portfolio value
- Cash balance
- Invested amount
- Total return percentage
- Win rate
- Number of trades

---

## 🚀 Quick Start

### 1. Start the Interactive Test

```bash
cd e:\trading_project\backend
python test_paper_trading.py
```

### 2. Menu Options

```
📋 MENU:
  1. View Portfolio       - See current positions and P&L
  2. Buy Stock           - Purchase shares
  3. Sell Stock          - Close positions
  4. Add Funds           - Deposit more virtual money
  5. Run Sample Trades   - Execute demo trades
  6. Exit                - Quit the program
```

---

## 📊 Example Usage

### Create Account
```
Initial Balance: ₹10,000
```

### Buy Stocks
```
Symbol: RELIANCE
Quantity: 5
Price: Use market price (y)

✅ Successfully bought 5 shares of RELIANCE
```

### View Portfolio
```
📊 PORTFOLIO SUMMARY
================================================================================

📊 Account: Test Account
💰 Initial Balance: ₹10,000.00
💵 Current Cash: ₹7,500.00
📈 Invested Amount: ₹2,500.00
💎 Current Value: ₹2,600.00
🏦 Total Portfolio Value: ₹10,100.00

📊 Performance:
  Unrealized P&L: +₹100.00
  Realized P&L: ₹0.00
  Total P&L: +₹100.00 (+1.00%)

📈 Statistics:
  Open Positions: 1
  Completed Trades: 0
  Win Rate: 0.0%

📋 Current Positions:
Symbol       Qty  Avg Price    Current        Value          P&L        %
--------------------------------------------------------------------------------
RELIANCE       5  ₹  500.00  ₹  520.00  ₹  2,600.00   +₹  100.00   +4.00%
```

### Sell Stocks
```
Symbol: RELIANCE
Quantity: 5
Price: Use market price (y)

✅ Successfully sold 5 shares of RELIANCE. P&L: ₹100 (+4.00%)
   Holding Period: 0 days
```

---

## 📈 Sample Trading Scenario

### Starting Capital: ₹10,000

#### Trade 1: Buy RELIANCE
- **Action**: Buy 5 shares @ ₹2,500/share
- **Cost**: ₹12,500
- **Remaining Cash**: ₹7,500

#### Trade 2: Buy TCS
- **Action**: Buy 3 shares @ ₹3,800/share
- **Cost**: ₹11,400
- **Remaining Cash**: ₹6,100

#### Trade 3: Buy INFY
- **Action**: Buy 10 shares @ ₹1,600/share
- **Cost**: ₹16,000
- **Remaining Cash**: ₹4,100

#### Portfolio Status
- **Cash**: ₹4,100
- **Invested**: ₹39,900
- **Total Value**: ₹44,000 (assuming 10% gain)
- **Total P&L**: +₹4,000 (+10%)

#### Trade 4: Sell RELIANCE (Profit Taking)
- **Action**: Sell 5 shares @ ₹2,750/share
- **Proceeds**: ₹13,750
- **P&L**: +₹1,250 (+10%)
- **New Cash**: ₹17,850

---

## 📊 Portfolio Metrics Explained

### Unrealized P&L
Profit/loss on **open positions** (not yet sold)
```
Unrealized P&L = Current Value - Invested Amount
```

### Realized P&L
Profit/loss on **closed trades** (already sold)
```
Realized P&L = Exit Amount - Entry Amount
```

### Total Return
Overall portfolio performance
```
Total Return % = (Total P&L / Initial Balance) × 100
```

### Win Rate
Percentage of profitable trades
```
Win Rate = (Winning Trades / Total Trades) × 100
```

---

## 🎯 Testing Strategies

### 1. Buy and Hold
```python
# Buy stocks and hold for analysis
manager.buy_stock(account_id, "RELIANCE", 10)
manager.buy_stock(account_id, "TCS", 5)

# Wait and check performance
summary = manager.get_portfolio_summary(account_id)
```

### 2. Quick Trades
```python
# Buy
manager.buy_stock(account_id, "INFY", 20)

# Sell immediately (test execution)
manager.sell_stock(account_id, "INFY", 20)
```

### 3. Partial Positions
```python
# Buy 100 shares
manager.buy_stock(account_id, "HDFCBANK", 100)

# Sell 50 (keep 50)
manager.sell_stock(account_id, "HDFCBANK", 50)
```

### 4. Add Funds
```python
# Start with ₹10,000
# Add more capital
manager.add_funds(account_id, Decimal("5000"))
# Now have ₹15,000 to trade
```

---

## 📋 Database Tables

### paper_accounts
- Account details
- Balance tracking
- Deposits/withdrawals

### paper_transactions
- All buy/sell/deposit/withdrawal records
- Complete audit trail

### paper_positions
- Current open positions
- Real-time P&L updates

### paper_trades
- Completed trades history
- Realized P&L
- Holding periods

### portfolio_snapshots
- Daily portfolio values
- Performance tracking over time

---

## 🔍 Advanced Features

### Position Averaging
```python
# Buy 10 @ ₹100 = ₹1,000
manager.buy_stock(account_id, "TCS", 10, Decimal("100"))

# Buy 10 more @ ₹120 = ₹1,200
manager.buy_stock(account_id, "TCS", 10, Decimal("120"))

# Average price = (₹1,000 + ₹1,200) / 20 = ₹110
```

### Automatic Price Fetching
```python
# Uses real-time NSE price
manager.buy_stock(account_id, "RELIANCE", 5)  # price=None

# Or specify custom price for testing
manager.buy_stock(account_id, "RELIANCE", 5, Decimal("2500"))
```

### Portfolio Updates
```python
# Updates all positions with current market prices
manager.update_positions(account_id)

# Get fresh portfolio summary
summary = manager.get_portfolio_summary(account_id)
```

---

## 🎓 Learning Objectives

### 1. Risk Management
- Test position sizing (don't invest more than 5% per stock)
- Practice stop-loss discipline
- Understand portfolio diversification

### 2. P&L Calculation
- See how profits/losses accumulate
- Understand realized vs unrealized gains
- Track overall portfolio performance

### 3. Trading Psychology
- Practice without emotional pressure
- Test strategies before real money
- Build confidence in system

### 4. System Validation
- Verify buy/sell logic works correctly
- Test edge cases (insufficient funds, etc.)
- Ensure accurate P&L calculations

---

## ⚠️ Important Notes

> [!NOTE]
> **Virtual Money Only**: This is paper trading. No real money is involved. Perfect for testing!

> [!TIP]
> **Use Real Prices**: The system fetches actual NSE prices, so you're testing with realistic market data.

> [!WARNING]
> **Database Required**: Make sure Docker containers are running (PostgreSQL) before testing.

---

## 🚀 Next Steps

After testing paper trading:

1. ✅ Verify buy/sell operations work
2. ✅ Confirm P&L calculations are accurate
3. ✅ Test portfolio management features
4. ⏭️ Add risk management rules (stop-loss, position limits)
5. ⏭️ Integrate with AI signal generation
6. ⏭️ Build automated trading strategies
7. ⏭️ Connect to real broker (Zerodha) for live trading

---

**Status**: ✅ **Paper Trading System Ready**  
**Test Script**: `test_paper_trading.py`  
**Starting Capital**: ₹10,000 (configurable)  
**Ready for**: Manual testing and strategy validation
