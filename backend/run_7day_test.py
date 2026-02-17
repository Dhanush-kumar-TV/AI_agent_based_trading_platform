"""
Run Automated Trading for 7 Days
Tests system with real-time data before going live
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from trading.automated_engine import run_automated_trading
from trading.performance_tracker import PerformanceTracker, print_weekly_report
from trading.paper_trading import get_paper_trading_manager
from database import get_db_context, init_db
from decimal import Decimal
import logging
from datetime import date

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('trading_log.txt', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def setup_trading_account():
    """Set up or get trading account"""
    with get_db_context() as db:
        manager = get_paper_trading_manager(db)
        
        # Check if account already exists
        from models.paper_trading import PaperAccount
        account = db.query(PaperAccount).filter_by(account_name="7-Day Test Account").first()
        
        if account:
            logger.info(f"Using existing account: {account.account_name} (ID: {account.id})")
            return account.id
            
        # Create new account if not found
        try:
            account = manager.create_account(
                account_name="7-Day Test Account",
                initial_balance=Decimal("10000.00")
            )
            logger.info(f"Created new account with ₹10,000")
            return account.id
        except Exception as e:
            logger.error(f"Failed to create account: {e}")
            # Fallback to ID 1 if all else fails
            return 1


def main():
    """Main function to run 7-day automated trading test"""
    
    print("=" * 80)
    print("🚀 ANTIGRAVITY - 7-DAY AUTOMATED TRADING TEST")
    print("=" * 80)
    print()
    print("📋 Test Plan:")
    print("  1. Run automated trading during market hours (9:15 AM - 3:30 PM IST)")
    print("  2. Execute trades based on real-time NSE data")
    print("  3. Track performance daily")
    print("  4. After 7 days, validate system for live trading")
    print()
    print("⚠️  This is PAPER TRADING - No real money involved")
    print("=" * 80)
    
    # Initialize database
    logger.info("Initializing database...")
    init_db()
    
    # Setup account
    account_id = setup_trading_account()
    
    # Show initial portfolio
    with get_db_context() as db:
        manager = get_paper_trading_manager(db)
        summary = manager.get_portfolio_summary(account_id)
        
        print(f"\n💼 Starting Portfolio:")
        print(f"  Account: {summary['account_name']}")
        print(f"  Balance: ₹{summary['current_balance']:,.2f}")
        print()
    
    # Ask for confirmation
    response = input("Start automated trading? (yes/no): ").strip().lower()
    
    if response != 'yes':
        print("❌ Cancelled")
        return
    
    print("\n" + "=" * 80)
    print("🎯 STARTING AUTOMATED TRADING")
    print("=" * 80)
    print()
    print("💡 Tips:")
    print("  - Press Ctrl+C to stop trading")
    print("  - System will trade during market hours only")
    print("  - Check 'trading_log.txt' for detailed logs")
    print()
    
    # Run automated trading
    try:
        run_automated_trading(account_id=account_id, mode="paper")
        
        # Record daily performance
        tracker = PerformanceTracker(account_id)
        tracker.record_daily_performance()
        
        # Show end-of-day summary
        with get_db_context() as db:
            manager = get_paper_trading_manager(db)
            summary = manager.get_portfolio_summary(account_id)
            
            print("\n" + "=" * 80)
            print("📊 END OF DAY SUMMARY")
            print("=" * 80)
            print(f"Portfolio Value: ₹{summary['total_portfolio_value']:,.2f}")
            print(f"Total P&L: ₹{summary['total_pnl']:+,.2f} ({summary['total_return_percent']:+.2f}%)")
            print(f"Trades: {summary['num_trades']}")
            print(f"Win Rate: {summary['win_rate']:.1f}%")
            print("=" * 80)
        
        # Check if we have 7 days of data
        print("\n📅 Checking 7-day performance...")
        ready, message = tracker.is_ready_for_live_trading()
        
        if ready:
            print("\n" + "=" * 80)
            print("🎉 SYSTEM VALIDATED FOR LIVE TRADING!")
            print("=" * 80)
            print_weekly_report(account_id)
            print("\n✅ You can now proceed with real money trading")
            print("⚠️  Remember to:")
            print("  1. Get Zerodha Kite API credentials")
            print("  2. Start with small capital (₹5,000-₹10,000)")
            print("  3. Monitor closely for first few weeks")
        else:
            print(f"\n⏳ {message}")
            print("Continue running automated trading daily until 7-day validation is complete")
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Trading stopped by user")
        
        # Still record performance
        tracker = PerformanceTracker(account_id)
        tracker.record_daily_performance()
        
        print("\n📊 Performance recorded for today")
    
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    main()
