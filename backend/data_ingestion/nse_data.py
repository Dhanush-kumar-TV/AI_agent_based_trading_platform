"""
NSE India Market Data Fetcher
Fetches real-time and historical data from NSE India (free, no API key required)
"""

import requests
import pandas as pd
import json
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import logging
from decimal import Decimal
import time

logger = logging.getLogger(__name__)


class NSEDataFetcher:
    """
    Fetch market data from NSE India
    
    Features:
    - Real-time stock quotes
    - Historical price data
    - Index data (NIFTY 50, BANK NIFTY, etc.)
    - Market status
    - Top gainers/losers
    - Most active stocks
    """
    
    BASE_URL = "https://www.nseindia.com"
    
    # NSE requires specific headers to prevent blocking
    HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Cache-Control': 'max-age=0',
    }
    
    def __init__(self):
        """Initialize NSE data fetcher with session"""
        self.session = requests.Session()
        self.session.headers.update(self.HEADERS)
        self.cookies = None
        self._initialize_session()
    
    def _initialize_session(self):
        """Initialize session by visiting NSE homepage to get cookies"""
        try:
            response = self.session.get(self.BASE_URL, timeout=10)
            self.cookies = response.cookies
            logger.info("NSE session initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize NSE session: {e}")
    
    def _make_request(self, url: str, params: Optional[Dict] = None) -> Optional[Dict]:
        """
        Make HTTP request to NSE with proper error handling
        
        Args:
            url: API endpoint URL
            params: Query parameters
            
        Returns:
            dict: JSON response or None if failed
        """
        try:
            response = self.session.get(
                url,
                params=params,
                cookies=self.cookies,
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed for {url}: {e}")
            # Retry with session reinitialization
            self._initialize_session()
            return None
        except json.JSONDecodeError as e:
            logger.error(f"Failed to decode JSON response: {e}")
            return None
    
    def get_quote(self, symbol: str) -> Optional[Dict]:
        """
        Get real-time quote for a stock
        
        Args:
            symbol: Stock symbol (e.g., "RELIANCE", "TCS", "INFY")
            
        Returns:
            dict: Quote data with price, volume, change, etc.
        """
        url = f"{self.BASE_URL}/api/quote-equity"
        params = {"symbol": symbol.upper()}
        
        data = self._make_request(url, params)
        
        if data and 'priceInfo' in data:
            price_info = data['priceInfo']
            
            quote = {
                'symbol': symbol,
                'last_price': Decimal(str(price_info.get('lastPrice', 0))),
                'change': Decimal(str(price_info.get('change', 0))),
                'pchange': Decimal(str(price_info.get('pChange', 0))),
                'open': Decimal(str(price_info.get('open', 0))),
                'high': Decimal(str(price_info.get('intraDayHighLow', {}).get('max', 0))),
                'low': Decimal(str(price_info.get('intraDayHighLow', {}).get('min', 0))),
                'close': Decimal(str(price_info.get('close', 0))),
                'volume': int(data.get('preOpenMarket', {}).get('totalTradedVolume', 0)),
                'timestamp': datetime.now(),
                'exchange': 'NSE'
            }
            
            logger.info(f"{symbol}: ₹{quote['last_price']} ({quote['pchange']:+.2f}%)")
            return quote
        
        return None
    
    def get_historical_data(
        self,
        symbol: str,
        from_date: datetime,
        to_date: datetime,
        series: str = "EQ"
    ) -> Optional[pd.DataFrame]:
        """
        Get historical price data for a stock
        
        Args:
            symbol: Stock symbol
            from_date: Start date
            to_date: End date
            series: Series type (EQ for equity)
            
        Returns:
            DataFrame: Historical OHLCV data
        """
        url = f"{self.BASE_URL}/api/historical/cm/equity"
        
        params = {
            "symbol": symbol.upper(),
            "series": f'["{series}"]',
            "from": from_date.strftime("%d-%m-%Y"),
            "to": to_date.strftime("%d-%m-%Y")
        }
        
        data = self._make_request(url, params)
        
        if data and 'data' in data:
            df = pd.DataFrame(data['data'])
            
            if not df.empty:
                # Rename columns
                df = df.rename(columns={
                    'CH_TIMESTAMP': 'date',
                    'CH_OPENING_PRICE': 'open',
                    'CH_TRADE_HIGH_PRICE': 'high',
                    'CH_TRADE_LOW_PRICE': 'low',
                    'CH_CLOSING_PRICE': 'close',
                    'CH_TOT_TRADED_QTY': 'volume',
                    'CH_TOT_TRADED_VAL': 'value'
                })
                
                # Convert date to datetime
                df['date'] = pd.to_datetime(df['date'])
                df = df.sort_values('date')
                
                # Select relevant columns
                df = df[['date', 'open', 'high', 'low', 'close', 'volume']]
                
                logger.info(f"Retrieved {len(df)} historical records for {symbol}")
                return df
        
        return None
    
    def get_index_quote(self, index_name: str = "NIFTY 50") -> Optional[Dict]:
        """
        Get real-time quote for an index
        
        Args:
            index_name: Index name (NIFTY 50, NIFTY BANK, etc.)
            
        Returns:
            dict: Index quote data
        """
        url = f"{self.BASE_URL}/api/allIndices"
        
        data = self._make_request(url)
        
        if data and 'data' in data:
            for index in data['data']:
                if index.get('index') == index_name:
                    return {
                        'index': index_name,
                        'last': Decimal(str(index.get('last', 0))),
                        'change': Decimal(str(index.get('percentChange', 0))),
                        'timestamp': datetime.now()
                    }
        
        return None
    
    def get_market_status(self) -> Dict:
        """
        Get current market status
        
        Returns:
            dict: Market status (open/closed) and timing
        """
        url = f"{self.BASE_URL}/api/marketStatus"
        
        data = self._make_request(url)
        
        if data and 'marketState' in data:
            markets = data['marketState']
            
            # Find equity market status
            equity_market = next(
                (m for m in markets if m.get('market') == 'Capital Market'),
                None
            )
            
            if equity_market:
                return {
                    'market': 'NSE',
                    'status': equity_market.get('marketStatus', 'Unknown'),
                    'timestamp': datetime.now()
                }
        
        return {'market': 'NSE', 'status': 'Unknown', 'timestamp': datetime.now()}
    
    def get_top_gainers(self, index: str = "NIFTY 50", limit: int = 10) -> List[Dict]:
        """
        Get top gaining stocks
        
        Args:
            index: Index to filter by
            limit: Number of stocks to return
            
        Returns:
            list: Top gaining stocks
        """
        url = f"{self.BASE_URL}/api/live-analysis-variations"
        params = {"index": index}
        
        data = self._make_request(url, params)
        
        if data and 'NIFTY' in data:
            gainers = data['NIFTY'].get('data', [])[:limit]
            
            return [
                {
                    'symbol': stock.get('symbol'),
                    'last_price': Decimal(str(stock.get('lastPrice', 0))),
                    'change': Decimal(str(stock.get('pChange', 0))),
                    'volume': int(stock.get('totalTradedVolume', 0))
                }
                for stock in gainers
            ]
        
        return []
    
    def get_top_losers(self, index: str = "NIFTY 50", limit: int = 10) -> List[Dict]:
        """
        Get top losing stocks
        
        Args:
            index: Index to filter by
            limit: Number of stocks to return
            
        Returns:
            list: Top losing stocks
        """
        # Similar to gainers but sorted by negative change
        gainers = self.get_top_gainers(index, limit=50)
        losers = sorted(gainers, key=lambda x: x['change'])[:limit]
        return losers
    
    def get_most_active(self, limit: int = 10) -> List[Dict]:
        """
        Get most actively traded stocks by volume
        
        Args:
            limit: Number of stocks to return
            
        Returns:
            list: Most active stocks
        """
        gainers = self.get_top_gainers("NIFTY 50", limit=50)
        active = sorted(gainers, key=lambda x: x['volume'], reverse=True)[:limit]
        return active
    
    def get_nifty50_stocks(self) -> List[str]:
        """
        Get list of NIFTY 50 constituent stocks
        
        Returns:
            list: Stock symbols
        """
        # NIFTY 50 constituents (as of 2024)
        return [
            "ADANIENT", "ADANIPORTS", "APOLLOHOSP", "ASIANPAINT", "AXISBANK",
            "BAJAJ-AUTO", "BAJFINANCE", "BAJAJFINSV", "BPCL", "BHARTIARTL",
            "BRITANNIA", "CIPLA", "COALINDIA", "DIVISLAB", "DRREDDY",
            "EICHERMOT", "GRASIM", "HCLTECH", "HDFCBANK", "HDFCLIFE",
            "HEROMOTOCO", "HINDALCO", "HINDUNILVR", "ICICIBANK", "ITC",
            "INDUSINDBK", "INFY", "JSWSTEEL", "KOTAKBANK", "LT",
            "M&M", "MARUTI", "NTPC", "NESTLEIND", "ONGC",
            "POWERGRID", "RELIANCE", "SBILIFE", "SBIN", "SUNPHARMA",
            "TCS", "TATACONSUM", "TATAMOTORS", "TATASTEEL", "TECHM",
            "TITAN", "UPL", "ULTRACEMCO", "WIPRO", "ZOMATO"
        ]
    
    
    def get_live_nifty50_data(self) -> List[Dict]:
        """
        Get live data for all NIFTY 50 stocks in a single request.
        Falls back to yfinance if NSE fails.
        """
        results = []
        
        # 1. Try NSE
        try:
            url = f"{self.BASE_URL}/api/equity-stockIndices"
            params = {"index": "NIFTY 50"}
            data = self._make_request(url, params)
            
            if data and 'data' in data:
                for item in data['data']:
                    if item.get('priority') == 0 or item.get('symbol') == "NIFTY 50": continue
                    symbol = item.get('symbol')
                    if not symbol: continue
                    results.append({
                        'symbol': symbol,
                        'last_price': float(item.get('lastPrice', 0)),
                        'change': float(item.get('pChange', 0)),
                        'open': float(item.get('open', 0)),
                        'high': float(item.get('dayHigh', 0)),
                        'low': float(item.get('dayLow', 0)),
                        'volume': int(item.get('totalTradedVolume', 0))
                    })
        except Exception as e:
            logger.error(f"NSE Fetch failed: {e}")

        if results: return results

        # 2. Fallback to yfinance
        try:
            import yfinance as yf
            import pandas as pd
            
            stocks = self.get_nifty50_stocks()
            yf_symbols = [s + ".NS" for s in stocks]
            
            # Fetch 1 day data
            df = yf.download(yf_symbols, period="1d", progress=False)
            
            if not df.empty and 'Close' in df:
                # Use latest available data
                closes = df['Close'].iloc[-1]
                opens = df['Open'].iloc[-1]
                
                for symbol in stocks:
                    yf_sym = symbol + ".NS"
                    if yf_sym not in closes.index: continue
                    
                    price = closes[yf_sym]
                    if pd.isna(price): continue
                    
                    price = float(price)
                    open_p = opens[yf_sym]
                    open_p = float(open_p) if not pd.isna(open_p) else price
                    
                    change = ((price - open_p) / open_p * 100) if open_p else 0.0
                    
                    results.append({
                        'symbol': symbol,
                        'last_price': price,
                        'change': change,
                        'open': open_p,
                        'high': price, 
                        'low': price,
                        'volume': 0 
                    })
        except Exception as e:
            logger.error(f"YFinance fallback failed: {e}")
            
        return results

    def search_stock(self, query: str) -> List[Dict]:
        """
        Search for stocks by name or symbol
        
        Args:
            query: Search query
            
        Returns:
            list: Matching stocks
        """
        url = f"{self.BASE_URL}/api/search/autocomplete"
        params = {"q": query}
        
        data = self._make_request(url, params)
        
        if data and 'symbols' in data:
            return [
                {
                    'symbol': stock.get('symbol'),
                    'name': stock.get('symbol_info', ''),
                    'exchange': 'NSE'
                }
                for stock in data['symbols'][:10]
            ]
        
        return []


# Global NSE fetcher instance
_nse_fetcher = None


def get_nse_fetcher() -> NSEDataFetcher:
    """Get or create NSE data fetcher instance"""
    global _nse_fetcher
    if _nse_fetcher is None:
        _nse_fetcher = NSEDataFetcher()
    return _nse_fetcher


# Convenience functions
def get_stock_price(symbol: str) -> Optional[Decimal]:
    """Get current price of a stock"""
    fetcher = get_nse_fetcher()
    quote = fetcher.get_quote(symbol)
    return quote['last_price'] if quote else None


def is_market_open() -> bool:
    """Check if market is currently open"""
    fetcher = get_nse_fetcher()
    status = fetcher.get_market_status()
    return status.get('status', '').lower() == 'open'
