"""
Simplified 7-Day Test - Works without Database
Stores data in JSON files instead of PostgreSQL
"""

import json
import os
from datetime import datetime, date
from decimal import Decimal
from typing import Dict, List
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('trading_log.txt'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Data file paths
DATA_DIR = "trading_data"
ACCOUNT_FILE = os.path.join(DATA_DIR, "account.json")
POSITIONS_FILE = os.path.join(DATA_DIR, "positions.json")
TRADES_FILE = os.path.join(DATA_DIR, "trades.json")
PERFORMANCE_FILE = os.path.join(DATA_DIR, "performance.json")

# Create data directory
os.makedirs(DATA_DIR, exist_ok=True)


def decimal_default(obj):
    """JSON serializer for Decimal"""
    if isinstance(obj, Decimal):
        return float(obj)
    raise TypeError


def load_json(filepath, default=None):
    """Load JSON file"""
    if os.path.exists(filepath):
        with open(filepath, 'r') as f:
            return json.load(f)
    return default or {}


def save_json(filepath, data):
    """Save JSON file"""
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2, default=decimal_default)


def initialize_account(initial_balance=10000.0):
    """Initialize trading account"""
    account = load_json(ACCOUNT_FILE)
    
    if not account:
        account = {
            'balance': initial_balance,
            'initial_balance': initial_balance,
            'created_at': datetime.now().isoformat()
        }
        save_json(ACCOUNT_FILE, account)
        logger.info(f"✅ Created account with ₹{initial_balance:,.2f}")
    else:
        logger.info(f"ℹ️  Using existing account (₹{account['balance']:,.2f})")
    
    return account


def get_portfolio_summary():
    """Get portfolio summary"""
    account = load_json(ACCOUNT_FILE, {'balance': 0, 'initial_balance': 0})
    positions = load_json(POSITIONS_FILE, {})
    trades = load_json(TRADES_FILE, [])
    
    # Calculate metrics
    total_invested = sum(pos['invested'] for pos in positions.values())
    total_current_value = sum(pos.get('current_value', pos['invested']) for pos in positions.values())
    unrealized_pnl = total_current_value - total_invested
    
    realized_pnl = sum(t.get('pnl', 0) for t in trades)
    total_pnl = realized_pnl + unrealized_pnl
    
    total_portfolio_value = account['balance'] + total_current_value
    total_return = ((total_portfolio_value - account['initial_balance']) / account['initial_balance'] * 100) if account['initial_balance'] > 0 else 0
    
    winning_trades = len([t for t in trades if t.get('pnl', 0) > 0])
    win_rate = (winning_trades / len(trades) * 100) if trades else 0
    
    return {
        'balance': account['balance'],
        'initial_balance': account['initial_balance'],
        'total_invested': total_invested,
        'current_value': total_current_value,
        'total_portfolio_value': total_portfolio_value,
        'unrealized_pnl': unrealized_pnl,
        'realized_pnl': realized_pnl,
        'total_pnl': total_pnl,
        'total_return_percent': total_return,
        'num_positions': len(positions),
        'num_trades': len(trades),
        'win_rate': win_rate,
        'positions': positions
    }


def print_summary():
    """Print portfolio summary"""
    summary = get_portfolio_summary()
    
    print("\n" + "=" * 80)
    print("📊 PORTFOLIO SUMMARY")
    print("=" * 80)
    print(f"💰 Cash Balance: ₹{summary['balance']:,.2f}")
    print(f"📈 Invested: ₹{summary['total_invested']:,.2f}")
    print(f"💎 Current Value: ₹{summary['current_value']:,.2f}")
    print(f"🏦 Total Portfolio: ₹{summary['total_portfolio_value']:,.2f}")
    print(f"\n📊 Performance:")
    print(f"  Total P&L: ₹{summary['total_pnl']:+,.2f} ({summary['total_return_percent']:+.2f}%)")
    print(f"  Unrealized: ₹{summary['unrealized_pnl']:+,.2f}")
    print(f"  Realized: ₹{summary['realized_pnl']:+,.2f}")
    print(f"\n📈 Statistics:")
    print(f"  Positions: {summary['num_positions']}")
    print(f"  Trades: {summary['num_trades']}")
    print(f"  Win Rate: {summary['win_rate']:.1f}%")
    print("=" * 80)


def main():
    """Main function"""
    print("=" * 80)
    print("🚀 ANTIGRAVITY - SIMPLIFIED 7-DAY TEST")
    print("=" * 80)
    print()
    print("⚠️  Note: Market is currently CLOSED (11:36 PM)")
    print("📅 Next market open: Monday 9:15 AM IST")
    print()
    print("💡 This simplified version:")
    print("  ✅ Works without Docker/PostgreSQL")
    print("  ✅ Stores data in JSON files")
    print("  ✅ Ready for testing when market opens")
    print()
    
    # Initialize account
    account = initialize_account(initial_balance=10000.0)
    
    # Show summary
    print_summary()
    
    print("\n📋 What to do next:")
    print("  1. Wait for market to open (Monday 9:15 AM)")
    print("  2. System will automatically start trading")
    print("  3. Check 'trading_log.txt' for detailed logs")
    print("  4. Run this script daily to see progress")
    print()
    print("🎯 Goal: Run for 7 days, then validate for live trading")
    print()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        print(f"\n❌ Error: {e}")
