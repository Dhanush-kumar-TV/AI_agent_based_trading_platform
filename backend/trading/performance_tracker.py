"""
7-Day Performance Tracker
Tracks trading performance over 1 week before going live
"""

from sqlalchemy import Column, Integer, String, Numeric, DateTime, Boolean, Date
from sqlalchemy.sql import func
from datetime import datetime, date, timedelta
from typing import Dict, List
import logging

from database import Base, get_db_context
from trading.paper_trading import get_paper_trading_manager

logger = logging.getLogger(__name__)


class DailyPerformance(Base):
    """Daily trading performance metrics"""
    __tablename__ = "daily_performance"
    
    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, nullable=False, index=True)
    trading_date = Column(Date, nullable=False, index=True)
    
    # Trading activity
    trades_executed = Column(Integer, default=0)
    buy_orders = Column(Integer, default=0)
    sell_orders = Column(Integer, default=0)
    
    # Portfolio values
    starting_balance = Column(Numeric(15, 2), nullable=False)
    ending_balance = Column(Numeric(15, 2), nullable=False)
    starting_portfolio_value = Column(Numeric(15, 2), nullable=False)
    ending_portfolio_value = Column(Numeric(15, 2), nullable=False)
    
    # P&L
    daily_pnl = Column(Numeric(15, 2), nullable=False)
    daily_return_percent = Column(Numeric(10, 2), nullable=False)
    
    # Performance
    winning_trades = Column(Integer, default=0)
    losing_trades = Column(Integer, default=0)
    win_rate = Column(Numeric(10, 2), default=0)
    
    # Risk metrics
    max_drawdown = Column(Numeric(10, 2), default=0)
    largest_win = Column(Numeric(15, 2), default=0)
    largest_loss = Column(Numeric(15, 2), default=0)
    
    created_at = Column(DateTime, server_default=func.now())


class PerformanceTracker:
    """
    Track trading performance over 7 days
    Validates system before live trading
    """
    
    def __init__(self, account_id: int):
        """Initialize performance tracker"""
        self.account_id = account_id
    
    def record_daily_performance(self, trading_date: date = None):
        """
        Record performance for a trading day
        
        Args:
            trading_date: Date to record (default: today)
        """
        if trading_date is None:
            trading_date = date.today()
        
        with get_db_context() as db:
            manager = get_paper_trading_manager(db)
            summary = manager.get_portfolio_summary(self.account_id)
            
            # Get trades for today
            from models.paper_trading import PaperTrade
            today_trades = db.query(PaperTrade).filter(
                PaperTrade.account_id == self.account_id,
                func.date(PaperTrade.exit_date) == trading_date
            ).all()
            
            # Calculate metrics
            winning_trades = len([t for t in today_trades if t.is_profitable])
            losing_trades = len([t for t in today_trades if not t.is_profitable])
            win_rate = (winning_trades / len(today_trades) * 100) if today_trades else 0
            
            largest_win = max([t.realized_pnl for t in today_trades if t.is_profitable], default=0)
            largest_loss = min([t.realized_pnl for t in today_trades if not t.is_profitable], default=0)
            
            # Create daily record
            daily_perf = DailyPerformance(
                account_id=self.account_id,
                trading_date=trading_date,
                trades_executed=len(today_trades),
                buy_orders=len([t for t in today_trades]),  # Simplified
                sell_orders=len([t for t in today_trades]),
                starting_balance=summary['initial_balance'],
                ending_balance=summary['current_balance'],
                starting_portfolio_value=summary['initial_balance'],
                ending_portfolio_value=summary['total_portfolio_value'],
                daily_pnl=summary['total_pnl'],
                daily_return_percent=summary['total_return_percent'],
                winning_trades=winning_trades,
                losing_trades=losing_trades,
                win_rate=win_rate,
                largest_win=largest_win,
                largest_loss=largest_loss
            )
            
            db.add(daily_perf)
            db.commit()
            
            logger.info(f"📊 Recorded performance for {trading_date}")
    
    def get_weekly_summary(self, days: int = 7) -> Dict:
        """
        Get performance summary for last N days
        
        Args:
            days: Number of days to analyze
            
        Returns:
            dict: Weekly performance metrics
        """
        with get_db_context() as db:
            end_date = date.today()
            start_date = end_date - timedelta(days=days)
            
            daily_records = db.query(DailyPerformance).filter(
                DailyPerformance.account_id == self.account_id,
                DailyPerformance.trading_date >= start_date,
                DailyPerformance.trading_date <= end_date
            ).order_by(DailyPerformance.trading_date).all()
            
            if not daily_records:
                return {'error': 'No trading data available'}
            
            # Calculate weekly metrics
            total_trades = sum(r.trades_executed for r in daily_records)
            total_winning = sum(r.winning_trades for r in daily_records)
            total_losing = sum(r.losing_trades for r in daily_records)
            
            weekly_win_rate = (total_winning / total_trades * 100) if total_trades > 0 else 0
            
            # P&L progression
            starting_value = daily_records[0].starting_portfolio_value
            ending_value = daily_records[-1].ending_portfolio_value
            total_return = ((ending_value - starting_value) / starting_value * 100) if starting_value > 0 else 0
            
            # Best and worst days
            best_day = max(daily_records, key=lambda r: r.daily_return_percent)
            worst_day = min(daily_records, key=lambda r: r.daily_return_percent)
            
            return {
                'period': f'{days} days',
                'trading_days': len(daily_records),
                'total_trades': total_trades,
                'winning_trades': total_winning,
                'losing_trades': total_losing,
                'win_rate': float(weekly_win_rate),
                'starting_value': float(starting_value),
                'ending_value': float(ending_value),
                'total_return_percent': float(total_return),
                'best_day': {
                    'date': str(best_day.trading_date),
                    'return': float(best_day.daily_return_percent)
                },
                'worst_day': {
                    'date': str(worst_day.trading_date),
                    'return': float(worst_day.daily_return_percent)
                },
                'daily_performance': [
                    {
                        'date': str(r.trading_date),
                        'trades': r.trades_executed,
                        'pnl': float(r.daily_pnl),
                        'return': float(r.daily_return_percent),
                        'win_rate': float(r.win_rate)
                    }
                    for r in daily_records
                ]
            }
    
    def is_ready_for_live_trading(self) -> tuple[bool, str]:
        """
        Check if system is ready for live trading
        
        Criteria:
        - At least 7 days of trading
        - Win rate > 55%
        - Positive overall return
        - No single day loss > 5%
        
        Returns:
            (ready, reason)
        """
        summary = self.get_weekly_summary(days=7)
        
        if 'error' in summary:
            return False, "Insufficient trading data (need 7 days)"
        
        if summary['trading_days'] < 7:
            return False, f"Only {summary['trading_days']} days of data (need 7)"
        
        if summary['win_rate'] < 55:
            return False, f"Win rate too low: {summary['win_rate']:.1f}% (need >55%)"
        
        if summary['total_return_percent'] < 0:
            return False, f"Negative overall return: {summary['total_return_percent']:.2f}%"
        
        # Check for catastrophic days
        worst_day_return = summary['worst_day']['return']
        if worst_day_return < -5:
            return False, f"Single day loss too high: {worst_day_return:.2f}% (max -5%)"
        
        return True, "✅ System validated! Ready for live trading"


def print_weekly_report(account_id: int):
    """Print formatted weekly performance report"""
    tracker = PerformanceTracker(account_id)
    summary = tracker.get_weekly_summary(days=7)
    
    if 'error' in summary:
        print(f"❌ {summary['error']}")
        return
    
    print("\n" + "=" * 80)
    print("📊 7-DAY PERFORMANCE REPORT")
    print("=" * 80)
    
    print(f"\n📈 Overall Performance:")
    print(f"  Trading Days: {summary['trading_days']}")
    print(f"  Total Trades: {summary['total_trades']}")
    print(f"  Win Rate: {summary['win_rate']:.1f}%")
    print(f"  Starting Value: ₹{summary['starting_value']:,.2f}")
    print(f"  Ending Value: ₹{summary['ending_value']:,.2f}")
    print(f"  Total Return: {summary['total_return_percent']:+.2f}%")
    
    print(f"\n🎯 Best Day: {summary['best_day']['date']} ({summary['best_day']['return']:+.2f}%)")
    print(f"📉 Worst Day: {summary['worst_day']['date']} ({summary['worst_day']['return']:+.2f}%)")
    
    print(f"\n📅 Daily Breakdown:")
    print(f"{'Date':<12} {'Trades':>7} {'P&L':>12} {'Return':>10} {'Win Rate':>10}")
    print("-" * 80)
    
    for day in summary['daily_performance']:
        print(f"{day['date']:<12} {day['trades']:>7} ₹{day['pnl']:>10,.2f} {day['return']:>+9.2f}% {day['win_rate']:>9.1f}%")
    
    print("\n" + "=" * 80)
    
    # Check if ready for live trading
    ready, message = tracker.is_ready_for_live_trading()
    print(f"\n{message}")
    print("=" * 80)
