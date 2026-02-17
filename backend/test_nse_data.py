"""
Test script for NSE India market data fetcher
Run this to verify NSE data integration is working
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_ingestion.market_data import get_market_data_fetcher
from datetime import datetime, timedelta
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def test_market_data():
    """Test NSE market data fetcher"""
    
    print("=" * 80)
    print("NSE INDIA MARKET DATA FETCHER - TEST")
    print("=" * 80)
    print()
    
    # Initialize fetcher
    fetcher = get_market_data_fetcher()
    
    # Test 1: Market Status
    print("📊 TEST 1: Market Status")
    print("-" * 80)
    status = fetcher.get_market_status()
    print(f"Market: {status['market']}")
    print(f"Status: {status['status']}")
    print(f"Is Open: {fetcher.is_market_open()}")
    print()
    
    # Test 2: NIFTY 50 Index
    print("📈 TEST 2: NIFTY 50 Index")
    print("-" * 80)
    nifty = fetcher.get_index_quote("NIFTY 50")
    if nifty:
        print(f"Index: {nifty['index']}")
        print(f"Value: {nifty['last']}")
        print(f"Change: {nifty['change']:+.2f}%")
    else:
        print("❌ Failed to fetch NIFTY 50 data")
    print()
    
    # Test 3: Individual Stock Quotes
    print("💹 TEST 3: Stock Quotes")
    print("-" * 80)
    
    test_stocks = ["RELIANCE", "TCS", "INFY", "HDFCBANK", "ICICIBANK"]
    
    for symbol in test_stocks:
        quote = fetcher.get_quote(symbol)
        if quote:
            print(f"{symbol:12} | ₹{quote['last_price']:>10} | {quote['pchange']:>+7.2f}% | Vol: {quote['volume']:>12,}")
        else:
            print(f"{symbol:12} | ❌ Failed to fetch")
    print()
    
    # Test 4: Historical Data
    print("📅 TEST 4: Historical Data (Last 30 Days)")
    print("-" * 80)
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    
    hist_data = fetcher.get_historical_data("RELIANCE", start_date, end_date)
    
    if hist_data is not None and not hist_data.empty:
        print(f"Retrieved {len(hist_data)} records for RELIANCE")
        print("\nLast 5 days:")
        print(hist_data.tail().to_string())
    else:
        print("❌ Failed to fetch historical data")
    print()
    
    # Test 5: Top Gainers
    print("🚀 TEST 5: Top 5 Gainers")
    print("-" * 80)
    
    gainers = fetcher.get_top_gainers(limit=5)
    if gainers:
        for i, stock in enumerate(gainers, 1):
            print(f"{i}. {stock['symbol']:12} | ₹{stock['last_price']:>10} | {stock['change']:>+7.2f}%")
    else:
        print("❌ Failed to fetch top gainers")
    print()
    
    # Test 6: Top Losers
    print("📉 TEST 6: Top 5 Losers")
    print("-" * 80)
    
    losers = fetcher.get_top_losers(limit=5)
    if losers:
        for i, stock in enumerate(losers, 1):
            print(f"{i}. {stock['symbol']:12} | ₹{stock['last_price']:>10} | {stock['change']:>+7.2f}%")
    else:
        print("❌ Failed to fetch top losers")
    print()
    
    # Test 7: Most Active
    print("🔥 TEST 7: Top 5 Most Active (by Volume)")
    print("-" * 80)
    
    active = fetcher.get_most_active(limit=5)
    if active:
        for i, stock in enumerate(active, 1):
            print(f"{i}. {stock['symbol']:12} | Vol: {stock['volume']:>12,} | ₹{stock['last_price']:>10}")
    else:
        print("❌ Failed to fetch most active stocks")
    print()
    
    print("=" * 80)
    print("✅ NSE DATA FETCHER TEST COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    try:
        test_market_data()
    except Exception as e:
        logger.error(f"Test failed with error: {e}", exc_info=True)
        print(f"\n❌ Test failed: {e}")
