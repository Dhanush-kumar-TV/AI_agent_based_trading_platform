"""
Manual Paper Trading Test Script
Interactive CLI for testing paper trading system
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from trading.paper_trading import get_paper_trading_manager
from database import get_db_context, init_db
from decimal import Decimal
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def print_header(title: str):
    """Print formatted header"""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)


def print_portfolio(summary: dict):
    """Print portfolio summary"""
    print_header("PORTFOLIO SUMMARY")
    
    print(f"\n📊 Account: {summary['account_name']}")
    print(f"💰 Initial Balance: ₹{summary['initial_balance']:,.2f}")
    print(f"💵 Current Cash: ₹{summary['current_balance']:,.2f}")
    print(f"📈 Invested Amount: ₹{summary['total_invested']:,.2f}")
    print(f"💎 Current Value: ₹{summary['current_value']:,.2f}")
    print(f"🏦 Total Portfolio Value: ₹{summary['total_portfolio_value']:,.2f}")
    
    print(f"\n📊 Performance:")
    print(f"  Unrealized P&L: ₹{summary['unrealized_pnl']:+,.2f}")
    print(f"  Realized P&L: ₹{summary['realized_pnl']:+,.2f}")
    print(f"  Total P&L: ₹{summary['total_pnl']:+,.2f} ({summary['total_return_percent']:+.2f}%)")
    
    print(f"\n📈 Statistics:")
    print(f"  Open Positions: {summary['num_positions']}")
    print(f"  Completed Trades: {summary['num_trades']}")
    print(f"  Win Rate: {summary['win_rate']:.1f}%")
    
    if summary['positions']:
        print(f"\n📋 Current Positions:")
        print(f"{'Symbol':<12} {'Qty':>6} {'Avg Price':>10} {'Current':>10} {'Value':>12} {'P&L':>12} {'%':>8}")
        print("-" * 80)
        for pos in summary['positions']:
            pnl_color = "+" if pos['pnl'] >= 0 else ""
            print(f"{pos['symbol']:<12} {pos['quantity']:>6} ₹{pos['average_price']:>9,.2f} ₹{pos['current_price']:>9,.2f} ₹{pos['current_value']:>11,.2f} {pnl_color}₹{pos['pnl']:>10,.2f} {pos['pnl_percent']:>+7.2f}%")


def main():
    """Main interactive testing function"""
    
    print_header("ANTIGRAVITY PAPER TRADING - MANUAL TEST")
    
    # Initialize database
    print("\n🔧 Initializing database...")
    init_db()
    
    with get_db_context() as db:
        manager = get_paper_trading_manager(db)
        
        # Create or get test account
        print("\n💼 Setting up test account...")
        account_name = "Test Account"
        initial_balance = Decimal("10000.00")  # ₹10,000 starting capital
        
        try:
            account = manager.create_account(account_name, initial_balance)
            print(f"✅ Created new account with ₹{initial_balance:,.2f}")
        except Exception as e:
            # Account might already exist
            account = db.query(manager.db.query(manager.db.query.__class__).first())
            print(f"ℹ️  Using existing account")
        
        account_id = 1  # Assuming first account
        
        # Interactive menu
        while True:
            print("\n" + "=" * 80)
            print("📋 MENU:")
            print("  1. View Portfolio")
            print("  2. Buy Stock")
            print("  3. Sell Stock")
            print("  4. Add Funds")
            print("  5. Run Sample Trades")
            print("  6. Exit")
            print("=" * 80)
            
            choice = input("\nEnter choice (1-6): ").strip()
            
            if choice == "1":
                # View Portfolio
                summary = manager.get_portfolio_summary(account_id)
                print_portfolio(summary)
            
            elif choice == "2":
                # Buy Stock
                print("\n📈 BUY STOCK")
                symbol = input("Enter stock symbol (e.g., RELIANCE, TCS): ").strip().upper()
                quantity = int(input("Enter quantity: "))
                
                use_market_price = input("Use current market price? (y/n): ").strip().lower()
                price = None
                if use_market_price != 'y':
                    price = Decimal(input("Enter price per share: "))
                
                success, message, position = manager.buy_stock(account_id, symbol, quantity, price)
                
                if success:
                    print(f"✅ {message}")
                else:
                    print(f"❌ {message}")
            
            elif choice == "3":
                # Sell Stock
                print("\n📉 SELL STOCK")
                symbol = input("Enter stock symbol: ").strip().upper()
                quantity = int(input("Enter quantity: "))
                
                use_market_price = input("Use current market price? (y/n): ").strip().lower()
                price = None
                if use_market_price != 'y':
                    price = Decimal(input("Enter price per share: "))
                
                success, message, trade = manager.sell_stock(account_id, symbol, quantity, price)
                
                if success:
                    print(f"✅ {message}")
                    if trade:
                        print(f"   Holding Period: {trade.holding_period_days} days")
                else:
                    print(f"❌ {message}")
            
            elif choice == "4":
                # Add Funds
                print("\n💰 ADD FUNDS")
                amount = Decimal(input("Enter amount to add: "))
                account = manager.add_funds(account_id, amount)
                print(f"✅ Added ₹{amount:,.2f}. New balance: ₹{account.current_balance:,.2f}")
            
            elif choice == "5":
                # Run Sample Trades
                print("\n🎯 RUNNING SAMPLE TRADES...")
                
                # Sample trade 1: Buy RELIANCE
                print("\n1️⃣ Buying 5 RELIANCE...")
                success, msg, _ = manager.buy_stock(account_id, "RELIANCE", 5)
                print(f"   {msg}")
                
                # Sample trade 2: Buy TCS
                print("\n2️⃣ Buying 3 TCS...")
                success, msg, _ = manager.buy_stock(account_id, "TCS", 3)
                print(f"   {msg}")
                
                # Sample trade 3: Buy INFY
                print("\n3️⃣ Buying 10 INFY...")
                success, msg, _ = manager.buy_stock(account_id, "INFY", 10)
                print(f"   {msg}")
                
                # Show portfolio
                print("\n📊 Updated Portfolio:")
                summary = manager.get_portfolio_summary(account_id)
                print_portfolio(summary)
                
                # Simulate selling one position
                print("\n4️⃣ Selling 5 RELIANCE...")
                success, msg, trade = manager.sell_stock(account_id, "RELIANCE", 5)
                print(f"   {msg}")
                
                # Final portfolio
                print("\n📊 Final Portfolio:")
                summary = manager.get_portfolio_summary(account_id)
                print_portfolio(summary)
            
            elif choice == "6":
                # Exit
                print("\n👋 Goodbye!")
                break
            
            else:
                print("❌ Invalid choice. Please try again.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Interrupted by user. Goodbye!")
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        print(f"\n❌ Error: {e}")
