"""
Seed Data Script
Populates the database with sample trades for demonstration purposes
"""
from decimal import Decimal
import logging
from datetime import datetime, timedelta
import random

from database import get_db_context
from trading.paper_trading import get_paper_trading_manager
from models.paper_trading import PaperAccount

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def seed_data():
    print("🚀 Starting seed process...")
    try:
        with get_db_context() as db:
            manager = get_paper_trading_manager(db)
            
            # 1. Get or Create Account
            account = db.query(PaperAccount).filter_by(account_name="7-Day Test Account").first()
            if not account:
                account = manager.create_account("7-Day Test Account", Decimal("10000.00"))
                print("Created new account")
            else:
                print(f"Using account: {account.account_name}")

            account_id = account.id
            
            # Inject funds to allow trading
            manager.add_funds(account_id, Decimal("1000000.00"))
            print("💰 Injected ₹1,000,000 for testing")
            
            # 2. Add some sample positions (Simulated Buy)
            print("Injecting sample positions...")
            
            # Buy RELIANCE
            res = manager.buy_stock(account_id, "RELIANCE", 10, Decimal("2450.00"))
            print(f"Bought RELIANCE: {res[0]}")
            
            # Buy TCS
            res = manager.buy_stock(account_id, "TCS", 5, Decimal("3800.00"))
            print(f"Bought TCS: {res[0]}")
            
            # Buy INFOSYS
            res = manager.buy_stock(account_id, "INFY", 15, Decimal("1450.00"))
            print(f"Bought INFY: {res[0]}")
            
            # --- NEW DIVERSE TRADES ---
            
            # Buy TATAMOTORS (Auto)
            res = manager.buy_stock(account_id, "TATAMOTORS", 100, Decimal("950.00"))
            print(f"Bought TATAMOTORS: {res[0]}")
            
            # Buy SUNPHARMA (Pharma)
            res = manager.buy_stock(account_id, "SUNPHARMA", 20, Decimal("1500.00"))
            print(f"Bought SUNPHARMA: {res[0]}")
            
            # Buy ICICIBANK (Banking)
            res = manager.buy_stock(account_id, "ICICIBANK", 30, Decimal("1050.00"))
            print(f"Bought ICICIBANK: {res[0]}")
            
            # Buy MARUTI (Auto)
            res = manager.buy_stock(account_id, "MARUTI", 2, Decimal("12000.00"))
            print(f"Bought MARUTI: {res[0]}")
            
            # 3. Simulate a quick trade (Buy then Sell)
            print("Injecting sample trade history...")
            
            # Buy and Sell HDFC Bank for a profit
            manager.buy_stock(account_id, "HDFCBANK", 20, Decimal("1500.00"))
            manager.sell_stock(account_id, "HDFCBANK", 20, Decimal("1550.00"))
            print("Executed HDFCBANK trade")
            
            print("✅ Database seeded successfully!")
            
    except Exception as e:
        print(f"❌ Error seeding database: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    seed_data()
