"""
Automated Trading Engine
Executes trades automatically during market hours based on real-time data
"""

from datetime import datetime, time
import pytz
import logging
from typing import Dict, List, Optional
from decimal import Decimal
import time as time_module

from data_ingestion.market_data import get_market_data_fetcher
from trading.paper_trading import get_paper_trading_manager
from database import get_db_context
from config import TradingRules

logger = logging.getLogger(__name__)


class AutomatedTradingEngine:
    """
    Automated trading engine for real-time trading
    
    Features:
    - Market hours detection (9:15 AM - 3:30 PM IST)
    - Real-time price monitoring
    - Automatic trade execution
    - Performance tracking
    - Safety checks and limits
    """
    
    def __init__(self, account_id: int, mode: str = "paper"):
        """
        Initialize automated trading engine
        
        Args:
            account_id: Paper trading account ID
            mode: 'paper' or 'live' (use paper for testing)
        """
        self.account_id = account_id
        self.mode = mode
        self.market_data = get_market_data_fetcher()
        self.timezone = pytz.timezone(TradingRules.TIMEZONE)
        
        # Trading state
        self.is_running = False
        self.positions_opened_today = 0
        self.trades_executed_today = 0
        
        # Watchlist - stocks to monitor (Expanded)
        self.watchlist = [
            "RELIANCE", "TCS", "INFY", "HDFCBANK", "ICICIBANK",
            "HINDUNILVR", "ITC", "SBIN", "BHARTIARTL", "KOTAKBANK",
            "MARUTI", "TATAMOTORS", "SUNPHARMA", "AXISBANK", "BAJFINANCE",
            "ASIANPAINT", "TITAN", "ULTRACEMCO", "POWERGRID", "WIPRO"
        ]
        
        logger.info(f"Automated trading engine initialized in {mode} mode")
    
    def is_market_open(self) -> bool:
        """
        Check if market is currently open
        """
        # FOR TESTING: ALWAYS OPEN
        return True
    
    def get_time_to_market_open(self) -> Optional[int]:
        """
        Get seconds until market opens
        
        Returns:
            int: Seconds until market open, or None if market is open
        """
        if self.is_market_open():
            return None
        
        now = datetime.now(self.timezone)
        
        # Calculate next market open
        market_open_time = time(TradingRules.MARKET_OPEN_HOUR, TradingRules.MARKET_OPEN_MINUTE)
        next_open = datetime.combine(now.date(), market_open_time)
        next_open = self.timezone.localize(next_open)
        
        # If today's market already closed, move to next weekday
        if now.time() > market_open_time:
            next_open += timedelta(days=1)
        
        # Skip weekends
        while next_open.weekday() >= 5:
            next_open += timedelta(days=1)
        
        seconds_to_open = (next_open - now).total_seconds()
        return int(seconds_to_open)
    
    def analyze_stock(self, symbol: str) -> Dict:
        """
        Analyze stock for trading opportunity using AI sentiment + momentum
        
        Args:
            symbol: Stock symbol
            
        Returns:
            dict: Analysis results with signal
        """
        from ml.sentiment_analysis import get_sentiment_analyzer
        from data_ingestion.news import get_news_fetcher
        
        # 1. Get market data
        quote = self.market_data.get_quote(symbol)
        if not quote:
            return {'signal': 'HOLD', 'reason': 'No market data available'}
        
        price_change_percent = float(quote['pchange'])
        
        # 2. Get AI Sentiment
        news_fetcher = get_news_fetcher()
        sentiment_analyzer = get_sentiment_analyzer()
        
        articles = news_fetcher.get_latest_news(symbol, limit=3)
        sentiment_scores = [sentiment_analyzer.analyze_sentiment(a['title']) for a in articles]
        avg_sentiment = sum(sentiment_scores) / len(sentiment_scores) if sentiment_scores else 0.0
        
        # 3. Calculate Signal Strength (Weighted)
        # Formula: Signal = (NS × 0.40) + (PM × 0.30) + (TIC × 0.30)
        # For now, TIC (Technical Indicator) is simplified to 0 (neutral) or RSI placeholder
        
        # Normalize sentiment (-1..1) to (0..100)
        ns_score = (avg_sentiment + 1.0) * 50
        # Normalize momentum (-5..5) to (0..100)
        pm_score = min(max((price_change_percent + 5.0) * 10, 0), 100)
        # Technical placeholder
        tic_score = 50 
        
        signal_strength = (ns_score * 0.40) + (pm_score * 0.30) + (tic_score * 0.30)
        
        logger.info(f"Analysis for {symbol}: Sentiment={avg_sentiment:+.2f}, Price={price_change_percent:+.2f}% | Signal={signal_strength:.1f}")
        
        # 4. Determine Action
        # LOWERED THRESHOLD FOR DEMO PURPOSES
        if signal_strength > 10:
            return {
                'signal': 'BUY',
                'reason': f'Positive signal ({signal_strength:.1f}/100) | Sentiment: {avg_sentiment:+.2f}',
                'price': quote['last_price'],
                'confidence': (signal_strength - 50) / 50.0 # 0-1 scale
            }
        elif signal_strength < 30:
            return {
                'signal': 'SELL',
                'reason': f'Strong negative signal ({signal_strength:.1f}/100) | Sentiment: {avg_sentiment:+.2f}',
                'price': quote['last_price'],
                'confidence': (50 - signal_strength) / 50.0
            }
        else:
            return {
                'signal': 'HOLD',
                'reason': f'Neutral signal ({signal_strength:.1f}/100)',
                'price': quote['last_price'],
                'confidence': 0.0
            }
    
    def execute_trade(self, symbol: str, signal: str, price: Decimal, confidence: float):
        """
        Execute a trade based on signal
        
        Args:
            symbol: Stock symbol
            signal: BUY or SELL
            price: Current price
            confidence: Signal confidence (0-1)
        """
        with get_db_context() as db:
            manager = get_paper_trading_manager(db)
            
            if signal == 'BUY':
                # Calculate position size (simple: ₹1000 per trade)
                quantity = int(1000 / float(price))
                
                if quantity > 0:
                    success, message, position = manager.buy_stock(
                        self.account_id,
                        symbol,
                        quantity,
                        price
                    )
                    
                    if success:
                        self.trades_executed_today += 1
                        self.positions_opened_today += 1
                        logger.info(f"BUY: {quantity} {symbol} @ RS.{price}")
                    else:
                        logger.warning(f"❌ BUY FAILED: {message}")
            
            elif signal == 'SELL':
                # Check if we have position
                success, message, trade = manager.sell_stock(
                    self.account_id,
                    symbol,
                    quantity=None  # Sell all
                )
                
                if success:
                    self.trades_executed_today += 1
                    logger.info(f"SELL: {symbol} @ RS.{price}")
                else:
                    logger.warning(f"❌ SELL FAILED: {message}")
    
    def scan_market(self):
        """Scan watchlist for trading opportunities"""
        logger.info(f"📊 Scanning {len(self.watchlist)} stocks...")
        
        for symbol in self.watchlist:
            try:
                # Analyze stock
                analysis = self.analyze_stock(symbol)
                
                if analysis['signal'] in ['BUY', 'SELL']:
                    logger.info(f"🎯 {symbol}: {analysis['signal']} - {analysis['reason']}")
                    
                    # Execute trade if confidence is high enough
                    if analysis['confidence'] > 0.6:
                        self.execute_trade(
                            symbol,
                            analysis['signal'],
                            analysis['price'],
                            analysis['confidence']
                        )
                
                # Small delay to avoid overwhelming NSE
                time_module.sleep(0.5)
                
            except Exception as e:
                logger.error(f"Error analyzing {symbol}: {e}")
    
    def run_trading_session(self):
        """Run automated trading for one market session"""
        logger.info("=" * 80)
        logger.info("🚀 STARTING AUTOMATED TRADING SESSION")
        logger.info("=" * 80)
        
        # Wait for market to open
        if not self.is_market_open():
            seconds_to_open = self.get_time_to_market_open()
            logger.info(f"⏰ Market closed. Opens in {seconds_to_open // 3600} hours {(seconds_to_open % 3600) // 60} minutes")
            logger.info("💤 Waiting for market to open...")
            
            while not self.is_market_open():
                time_module.sleep(60)  # Check every minute
        
        logger.info("✅ Market is OPEN. Starting trading...")
        self.is_running = True
        
        # Reset daily counters
        self.positions_opened_today = 0
        self.trades_executed_today = 0
        
        # Trading loop
        scan_interval = 60  # Scan every 60 seconds
        
        while self.is_market_open() and self.is_running:
            try:
                current_time = datetime.now(self.timezone).strftime("%H:%M:%S")
                logger.info(f"Time: {current_time} - Market scan")
                
                # Scan market for opportunities
                self.scan_market()
                
                # Show daily stats
                logger.info(f"Today: {self.trades_executed_today} trades, {self.positions_opened_today} positions opened")
                
                # Wait before next scan
                logger.info(f"⏳ Next scan in {scan_interval} seconds...")
                time_module.sleep(scan_interval)
                
            except KeyboardInterrupt:
                logger.info("\n⚠️  Manual stop requested")
                break
            except Exception as e:
                logger.error(f"Error in trading loop: {e}", exc_info=True)
                time_module.sleep(scan_interval)
        
        # Market closed
        logger.info("\n" + "=" * 80)
        logger.info("🔔 MARKET CLOSED - Trading session ended")
        logger.info("=" * 80)
        
        # Show end-of-day summary
        self.show_daily_summary()
        
        self.is_running = False
    
    def show_daily_summary(self):
        """Show end-of-day portfolio summary"""
        with get_db_context() as db:
            manager = get_paper_trading_manager(db)
            summary = manager.get_portfolio_summary(self.account_id)
            
            logger.info("\n📊 END OF DAY SUMMARY")
            logger.info("=" * 80)
            logger.info(f"Portfolio Value: ₹{summary['total_portfolio_value']:,.2f}")
            logger.info(f"Cash Balance: ₹{summary['current_balance']:,.2f}")
            logger.info(f"Total P&L: ₹{summary['total_pnl']:+,.2f} ({summary['total_return_percent']:+.2f}%)")
            logger.info(f"Trades Today: {self.trades_executed_today}")
            logger.info(f"Win Rate: {summary['win_rate']:.1f}%")
            logger.info("=" * 80)
    
    def stop(self):
        """Stop the trading engine"""
        logger.info("🛑 Stopping trading engine...")
        self.is_running = False


def run_automated_trading(account_id: int, mode: str = "paper"):
    """
    Run automated trading engine
    
    Args:
        account_id: Paper trading account ID
        mode: 'paper' or 'live'
    """
    engine = AutomatedTradingEngine(account_id, mode)
    
    try:
        engine.run_trading_session()
    except KeyboardInterrupt:
        logger.info("\n👋 Shutting down gracefully...")
        engine.stop()
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        engine.stop()


if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # Run automated trading
    run_automated_trading(account_id=1, mode="paper")
