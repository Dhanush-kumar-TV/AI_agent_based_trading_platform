# 7-Day Automated Trading Test - Complete Guide

## 🎯 Overview

This system runs **automated trading** during market hours (9:15 AM - 3:30 PM IST) for **7 consecutive days** using real-time NSE data. After validation, you can proceed with real money trading.

---

## 📋 Test Plan

### Week 1: Paper Trading Validation

**Objective**: Validate trading system with virtual money before risking real capital

**Duration**: 7 trading days (Monday - Friday, excluding weekends/holidays)

**Process**:
1. System starts at 9:15 AM IST automatically
2. Scans watchlist every 60 seconds
3. Executes trades based on real-time signals
4. Closes at 3:30 PM IST
5. Records daily performance
6. Repeats for 7 days

---

## 🚀 How to Run

### Start Automated Trading

```bash
cd e:\trading_project\backend
python run_7day_test.py
```

### What Happens

1. **System initializes** with ₹10,000 virtual capital
2. **Waits for market open** (9:15 AM IST)
3. **Scans 10 stocks** every minute:
   - RELIANCE, TCS, INFY, HDFCBANK, ICICIBANK
   - HINDUNILVR, ITC, SBIN, BHARTIARTL, KOTAKBANK
4. **Executes trades** when signals detected
5. **Tracks performance** throughout the day
6. **Closes at 3:30 PM** with daily summary

---

## 📊 Trading Strategy (Simple Momentum)

### Buy Signal
- Stock price up >2% for the day
- Confidence: Higher % change = higher confidence
- Position size: ₹1,000 per trade

### Sell Signal
- Stock price down >2% for the day
- Closes position if held
- Records profit/loss

### Hold Signal
- Price change between -2% and +2%
- No action taken

> **Note**: This is a simple strategy for testing. In production, this will use AI sentiment analysis + technical indicators + news analysis.

---

## 📈 Performance Tracking

### Daily Metrics
- Trades executed
- Buy/sell orders
- Portfolio value
- Daily P&L
- Win rate
- Largest win/loss

### Weekly Summary
- Total trades (7 days)
- Overall win rate
- Total return %
- Best/worst day
- Consistency

---

## ✅ Validation Criteria

After 7 days, system checks if ready for live trading:

### Requirements
1. ✅ **7 trading days** completed
2. ✅ **Win rate > 55%** (more wins than losses)
3. ✅ **Positive overall return** (profitable)
4. ✅ **Max single day loss < 5%** (risk controlled)

### If Validated
```
🎉 SYSTEM VALIDATED FOR LIVE TRADING!
✅ You can now proceed with real money trading
```

### If Not Validated
```
⏳ Continue testing
- Adjust strategy parameters
- Run for more days
- Analyze what went wrong
```

---

## 📅 Sample 7-Day Schedule

### Day 1 (Monday)
```
09:15 AM - Market opens, system starts
09:16 AM - First scan, buy RELIANCE (+2.5%)
10:30 AM - Buy TCS (+3.1%)
02:15 PM - Sell RELIANCE (+1.8% profit)
03:30 PM - Market closes
Result: +₹180 (+1.8%)
```

### Day 2 (Tuesday)
```
09:15 AM - Market opens
11:00 AM - Buy INFY (+2.2%)
03:30 PM - Market closes (holding INFY)
Result: +₹50 (+0.5%)
```

### ... Continue for 7 days

### Day 7 (Next Monday)
```
Final Results:
- Total Trades: 42
- Win Rate: 62%
- Total Return: +8.5%
- Status: ✅ VALIDATED
```

---

## 🎛️ System Controls

### Start Trading
```bash
python run_7day_test.py
```

### Stop Trading
Press `Ctrl+C` to stop gracefully

### View Performance
```bash
python -c "from trading.performance_tracker import print_weekly_report; print_weekly_report(1)"
```

### Check Logs
```bash
type trading_log.txt
```

---

## 📊 Example Output

### During Trading
```
================================================================================
🚀 STARTING AUTOMATED TRADING SESSION
================================================================================
✅ Market is OPEN. Starting trading...

⏰ 09:16:23 - Market scan
📊 Scanning 10 stocks...
🎯 RELIANCE: BUY - Strong upward momentum: +2.75%
✅ BUY: 4 RELIANCE @ ₹2,500
📊 Today: 1 trades, 1 positions opened
⏳ Next scan in 60 seconds...

⏰ 09:17:23 - Market scan
📊 Scanning 10 stocks...
...
```

### End of Day
```
================================================================================
🔔 MARKET CLOSED - Trading session ended
================================================================================

📊 END OF DAY SUMMARY
================================================================================
Portfolio Value: ₹10,250.00
Cash Balance: ₹7,500.00
Total P&L: +₹250.00 (+2.50%)
Trades Today: 5
Win Rate: 60.0%
================================================================================
```

### After 7 Days
```
================================================================================
📊 7-DAY PERFORMANCE REPORT
================================================================================

📈 Overall Performance:
  Trading Days: 7
  Total Trades: 42
  Win Rate: 62.0%
  Starting Value: ₹10,000.00
  Ending Value: ₹10,850.00
  Total Return: +8.50%

🎯 Best Day: 2026-01-20 (+3.20%)
📉 Worst Day: 2026-01-22 (-0.50%)

📅 Daily Breakdown:
Date         Trades         P&L     Return  Win Rate
--------------------------------------------------------------------------------
2026-01-20        6  ₹   320.00     +3.20%      66.7%
2026-01-21        5  ₹   150.00     +1.50%      60.0%
2026-01-22        7  ₹   -50.00     -0.50%      42.9%
2026-01-23        8  ₹   280.00     +2.80%      75.0%
2026-01-24        6  ₹   100.00     +1.00%      66.7%
2026-01-27        5  ₹    30.00     +0.30%      60.0%
2026-01-28        5  ₹    20.00     +0.20%      60.0%

================================================================================

✅ System validated! Ready for live trading

================================================================================
```

---

## 🔄 After Validation: Going Live

### Step 1: Get Zerodha Credentials
1. Sign up at https://zerodha.com/
2. Get Kite Connect API access
3. Add credentials to `.env`

### Step 2: Start Small
```python
# Start with ₹5,000-₹10,000 real money
# Don't risk everything at once
initial_capital = Decimal("5000.00")
```

### Step 3: Monitor Closely
- Watch first week of live trading carefully
- Verify trades execute correctly
- Check P&L matches expectations
- Be ready to stop if issues arise

### Step 4: Scale Gradually
- Week 1: ₹5,000
- Week 2: ₹10,000
- Month 2: ₹25,000
- Month 3+: Scale based on performance

---

## ⚠️ Important Notes

> [!WARNING]
> **Paper Trading First**: Always complete 7-day validation before using real money. No exceptions!

> [!CAUTION]
> **Risk Management**: Even after validation, start with small capital. Trading involves risk of loss.

> [!NOTE]
> **Market Hours**: System only trades 9:15 AM - 3:30 PM IST. Outside these hours, it waits.

> [!TIP]
> **Run Daily**: For best results, run the system every trading day for 7 consecutive days.

---

## 🆘 Troubleshooting

### "Market closed" message
- Check time: Must be 9:15 AM - 3:30 PM IST
- Check day: Monday-Friday only (no weekends)

### No trades executing
- Check NSE data connection
- Verify stocks are moving >2%
- Check account has sufficient balance

### Performance not recorded
- Ensure database is running (Docker)
- Check logs in `trading_log.txt`

---

## 📚 Files

- `automated_engine.py` - Core trading engine
- `performance_tracker.py` - 7-day performance tracking
- `run_7day_test.py` - Main test script
- `trading_log.txt` - Detailed execution logs

---

**Status**: ✅ **Ready for 7-Day Test**  
**Starting Capital**: ₹10,000 (virtual)  
**Trading Hours**: 9:15 AM - 3:30 PM IST  
**Validation**: After 7 days  
**Next Step**: Run `python run_7day_test.py`
