"""
Quick Test - Verify System is Working
"""

print("=" * 80)
print("🚀 ANTIGRAVITY TRADING SYSTEM - QUICK TEST")
print("=" * 80)
print()

# Test 1: Import modules
print("📦 Test 1: Checking imports...")
try:
    from data_ingestion.market_data import get_market_data_fetcher
    print("✅ Market data module loaded")
except Exception as e:
    print(f"❌ Failed to import market data: {e}")
    exit(1)

# Test 2: Fetch real-time data
print("\n📊 Test 2: Fetching NSE data...")
try:
    fetcher = get_market_data_fetcher()
    print("✅ Market data fetcher initialized")
    
    # Get RELIANCE quote
    print("\n💹 Fetching RELIANCE quote...")
    quote = fetcher.get_quote("RELIANCE")
    
    if quote:
        print(f"✅ RELIANCE: ₹{quote['last_price']} ({quote['pchange']:+.2f}%)")
        print(f"   Open: ₹{quote['open']}")
        print(f"   High: ₹{quote['high']}")
        print(f"   Low: ₹{quote['low']}")
        print(f"   Volume: {quote['volume']:,}")
    else:
        print("⚠️  Could not fetch RELIANCE data (market might be closed)")
        
except Exception as e:
    print(f"❌ Error fetching data: {e}")

# Test 3: Check market status
print("\n🏦 Test 3: Checking market status...")
try:
    status = fetcher.get_market_status()
    print(f"✅ Market: {status['market']}")
    print(f"   Status: {status['status']}")
    print(f"   Is Open: {fetcher.is_market_open()}")
except Exception as e:
    print(f"❌ Error checking market status: {e}")

# Test 4: Get NIFTY 50
print("\n📈 Test 4: Fetching NIFTY 50 index...")
try:
    nifty = fetcher.get_index_quote("NIFTY 50")
    if nifty:
        print(f"✅ NIFTY 50: {nifty['last']} ({nifty['change']:+.2f}%)")
    else:
        print("⚠️  Could not fetch NIFTY 50 data")
except Exception as e:
    print(f"❌ Error fetching NIFTY: {e}")

# Test 5: Get multiple quotes
print("\n💼 Test 5: Fetching multiple stock quotes...")
try:
    symbols = ["TCS", "INFY", "HDFCBANK"]
    print(f"   Fetching: {', '.join(symbols)}")
    
    for symbol in symbols:
        quote = fetcher.get_quote(symbol)
        if quote:
            print(f"   ✅ {symbol:12} ₹{quote['last_price']:>10} ({quote['pchange']:>+7.2f}%)")
        else:
            print(f"   ⚠️  {symbol:12} No data")
            
except Exception as e:
    print(f"❌ Error: {e}")

print("\n" + "=" * 80)
print("✅ SYSTEM TEST COMPLETE!")
print("=" * 80)
print()
print("📋 Next Steps:")
print("  1. Run manual paper trading: python test_paper_trading.py")
print("  2. Run full NSE test: python test_nse_data.py")
print("  3. Start 7-day automated test: python run_7day_test.py")
print()
