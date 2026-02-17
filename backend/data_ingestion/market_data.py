"""
Market Data Fetcher - Unified interface for Indian market data
Combines NSE India (free) and yfinance (backup) data sources
"""

import yfinance as yf
import pandas as pd
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from decimal import Decimal
import logging

from data_ingestion.nse_data import get_nse_fetcher

logger = logging.getLogger(__name__)


class MarketDataFetcher:
    """
    Unified market data fetcher for Indian stocks
    
    Priority:
    1. NSE India (free, real-time)
    2. yfinance (free, 15-min delayed)
    """
    
    def __init__(self):
        """Initialize market data fetcher"""
        self.nse = get_nse_fetcher()
        logger.info("Market data fetcher initialized")
    
    def get_quote(self, symbol: str, use_yfinance: bool = False) -> Optional[Dict]:
        """
        Get real-time quote for a stock
        
        Args:
            symbol: Stock symbol (e.g., "RELIANCE", "TCS")
            use_yfinance: Force use of yfinance instead of NSE
            
        Returns:
            dict: Quote data
        """
        if not use_yfinance:
            # Try NSE first
            quote = self.nse.get_quote(symbol)
            if quote:
                return quote
            
            logger.warning(f"NSE quote failed for {symbol}, trying yfinance")
        
        # Fallback to yfinance
        return self._get_yfinance_quote(symbol)
    
    def _get_yfinance_quote(self, symbol: str) -> Optional[Dict]:
        """
        Get quote from yfinance (backup source)
        
        Args:
            symbol: Stock symbol
            
        Returns:
            dict: Quote data
        """
        try:
            # Add .NS suffix for NSE stocks
            ticker_symbol = f"{symbol}.NS"
            ticker = yf.Ticker(ticker_symbol)
            info = ticker.info
            
            # Get latest price data
            hist = ticker.history(period="1d")
            
            if hist.empty:
                logger.error(f"No data from yfinance for {symbol}")
                return None
            
            latest = hist.iloc[-1]
            
            quote = {
                'symbol': symbol,
                'last_price': Decimal(str(latest['Close'])),
                'change': Decimal(str(latest['Close'] - info.get('previousClose', latest['Close']))),
                'pchange': Decimal(str(((latest['Close'] - info.get('previousClose', latest['Close'])) / info.get('previousClose', latest['Close'])) * 100)),
                'open': Decimal(str(latest['Open'])),
                'high': Decimal(str(latest['High'])),
                'low': Decimal(str(latest['Low'])),
                'close': Decimal(str(latest['Close'])),
                'volume': int(latest['Volume']),
                'timestamp': datetime.now(),
                'exchange': 'NSE',
                'source': 'yfinance'
            }
            
            logger.info(f"{symbol} (yfinance): ₹{quote['last_price']} ({quote['pchange']:+.2f}%)")
            return quote
            
        except Exception as e:
            logger.error(f"yfinance quote failed for {symbol}: {e}")
            return None
    
    def get_historical_data(
        self,
        symbol: str,
        from_date: datetime,
        to_date: datetime,
        use_yfinance: bool = False
    ) -> Optional[pd.DataFrame]:
        """
        Get historical price data
        
        Args:
            symbol: Stock symbol
            from_date: Start date
            to_date: End date
            use_yfinance: Force use of yfinance
            
        Returns:
            DataFrame: Historical OHLCV data
        """
        if not use_yfinance:
            # Try NSE first
            df = self.nse.get_historical_data(symbol, from_date, to_date)
            if df is not None and not df.empty:
                return df
            
            logger.warning(f"NSE historical data failed for {symbol}, trying yfinance")
        
        # Fallback to yfinance
        return self._get_yfinance_historical(symbol, from_date, to_date)
    
    def _get_yfinance_historical(
        self,
        symbol: str,
        from_date: datetime,
        to_date: datetime
    ) -> Optional[pd.DataFrame]:
        """
        Get historical data from yfinance
        
        Args:
            symbol: Stock symbol
            from_date: Start date
            to_date: End date
            
        Returns:
            DataFrame: Historical data
        """
        try:
            ticker_symbol = f"{symbol}.NS"
            ticker = yf.Ticker(ticker_symbol)
            
            df = ticker.history(
                start=from_date.strftime("%Y-%m-%d"),
                end=to_date.strftime("%Y-%m-%d")
            )
            
            if df.empty:
                logger.error(f"No historical data from yfinance for {symbol}")
                return None
            
            # Standardize column names
            df = df.reset_index()
            df = df.rename(columns={
                'Date': 'date',
                'Open': 'open',
                'High': 'high',
                'Low': 'low',
                'Close': 'close',
                'Volume': 'volume'
            })
            
            df = df[['date', 'open', 'high', 'low', 'close', 'volume']]
            
            logger.info(f"Retrieved {len(df)} historical records for {symbol} (yfinance)")
            return df
            
        except Exception as e:
            logger.error(f"yfinance historical data failed for {symbol}: {e}")
            return None
    
    def get_multiple_quotes(self, symbols: List[str]) -> Dict[str, Dict]:
        """
        Get quotes for multiple stocks
        
        Args:
            symbols: List of stock symbols
            
        Returns:
            dict: Symbol -> quote data mapping
        """
        quotes = {}
        
        for symbol in symbols:
            quote = self.get_quote(symbol)
            if quote:
                quotes[symbol] = quote
        
        return quotes
    
    def get_nifty50_quotes(self) -> Dict[str, Dict]:
        """
        Get quotes for all NIFTY 50 stocks
        
        Returns:
            dict: Symbol -> quote data mapping
        """
        nifty50_stocks = self.nse.get_nifty50_stocks()
        return self.get_multiple_quotes(nifty50_stocks)
    
    def get_index_quote(self, index_name: str = "NIFTY 50") -> Optional[Dict]:
        """
        Get index quote
        
        Args:
            index_name: Index name
            
        Returns:
            dict: Index quote
        """
        return self.nse.get_index_quote(index_name)
    
    def get_market_status(self) -> Dict:
        """Get current market status"""
        return self.nse.get_market_status()
    
    def is_market_open(self) -> bool:
        """Check if market is open"""
        status = self.get_market_status()
        return status.get('status', '').lower() == 'open'
    
    def get_top_gainers(self, limit: int = 10) -> List[Dict]:
        """Get top gaining stocks"""
        return self.nse.get_top_gainers(limit=limit)
    
    def get_top_losers(self, limit: int = 10) -> List[Dict]:
        """Get top losing stocks"""
        return self.nse.get_top_losers(limit=limit)
    
    def get_most_active(self, limit: int = 10) -> List[Dict]:
        """Get most actively traded stocks"""
        return self.nse.get_most_active(limit=limit)


# Global market data fetcher instance
_market_data_fetcher = None


def get_market_data_fetcher() -> MarketDataFetcher:
    """Get or create market data fetcher instance"""
    global _market_data_fetcher
    if _market_data_fetcher is None:
        _market_data_fetcher = MarketDataFetcher()
    return _market_data_fetcher
