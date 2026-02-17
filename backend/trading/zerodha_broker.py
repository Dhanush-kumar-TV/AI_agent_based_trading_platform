"""
Zerodha Kite API Integration for Indian Market
Handles authentication, order execution, and market data
"""

from kiteconnect import KiteConnect
from kiteconnect.exceptions import KiteException
import logging
from typing import Dict, List, Optional
from datetime import datetime
from decimal import Decimal

from config import settings

logger = logging.getLogger(__name__)


class ZerodhaBroker:
    """
    Zerodha Kite API wrapper for trading operations
    
    Documentation: https://kite.trade/docs/connect/v3/
    """
    
    def __init__(self):
        """Initialize Zerodha Kite connection"""
        self.api_key = settings.zerodha_api_key
        self.api_secret = settings.zerodha_api_secret
        self.access_token = settings.zerodha_access_token
        
        # Initialize Kite Connect
        self.kite = KiteConnect(api_key=self.api_key)
        
        # Set access token if available
        if self.access_token:
            self.kite.set_access_token(self.access_token)
            logger.info("Zerodha Kite initialized with access token")
        else:
            logger.warning("No access token set. Authentication required.")
    
    def get_login_url(self) -> str:
        """
        Get the login URL for Zerodha authentication
        
        Returns:
            str: Login URL to redirect user for authentication
        """
        login_url = self.kite.login_url()
        logger.info(f"Zerodha login URL: {login_url}")
        return login_url
    
    def generate_session(self, request_token: str) -> Dict:
        """
        Generate session using request token obtained after login
        
        Args:
            request_token: Token received after user login redirect
            
        Returns:
            dict: Session data including access_token
        """
        try:
            data = self.kite.generate_session(
                request_token=request_token,
                api_secret=self.api_secret
            )
            self.access_token = data["access_token"]
            self.kite.set_access_token(self.access_token)
            
            logger.info("Zerodha session generated successfully")
            logger.info(f"Access token: {self.access_token[:10]}...")
            
            # Save access token to environment (in production, save to secure storage)
            # TODO: Implement secure token storage
            
            return data
        except KiteException as e:
            logger.error(f"Failed to generate session: {e}")
            raise
    
    def get_profile(self) -> Dict:
        """
        Get user profile information
        
        Returns:
            dict: User profile data
        """
        try:
            profile = self.kite.profile()
            logger.info(f"User: {profile['user_name']} ({profile['email']})")
            return profile
        except KiteException as e:
            logger.error(f"Failed to get profile: {e}")
            raise
    
    def get_margins(self) -> Dict:
        """
        Get account margins (available funds)
        
        Returns:
            dict: Margin data for equity and commodity segments
        """
        try:
            margins = self.kite.margins()
            equity_margin = margins.get('equity', {})
            
            logger.info(f"Available margin: ₹{equity_margin.get('available', {}).get('live_balance', 0)}")
            return margins
        except KiteException as e:
            logger.error(f"Failed to get margins: {e}")
            raise
    
    def get_positions(self) -> Dict:
        """
        Get current positions
        
        Returns:
            dict: Net and day positions
        """
        try:
            positions = self.kite.positions()
            logger.info(f"Net positions: {len(positions['net'])}")
            return positions
        except KiteException as e:
            logger.error(f"Failed to get positions: {e}")
            raise
    
    def get_holdings(self) -> List[Dict]:
        """
        Get holdings (long-term investments)
        
        Returns:
            list: List of holdings
        """
        try:
            holdings = self.kite.holdings()
            logger.info(f"Total holdings: {len(holdings)}")
            return holdings
        except KiteException as e:
            logger.error(f"Failed to get holdings: {e}")
            raise
    
    def place_order(
        self,
        symbol: str,
        exchange: str,
        transaction_type: str,
        quantity: int,
        order_type: str = "MARKET",
        product: str = "MIS",  # MIS for intraday, CNC for delivery
        price: Optional[float] = None,
        trigger_price: Optional[float] = None,
        variety: str = "regular"
    ) -> str:
        """
        Place an order
        
        Args:
            symbol: Trading symbol (e.g., "RELIANCE", "TCS")
            exchange: Exchange (NSE, BSE, NFO, etc.)
            transaction_type: BUY or SELL
            quantity: Number of shares
            order_type: MARKET, LIMIT, SL, SL-M
            product: MIS (intraday), CNC (delivery), NRML (normal)
            price: Limit price (for LIMIT orders)
            trigger_price: Trigger price (for SL orders)
            variety: regular, amo, co, iceberg
            
        Returns:
            str: Order ID
        """
        try:
            order_params = {
                "tradingsymbol": symbol,
                "exchange": exchange,
                "transaction_type": transaction_type,
                "quantity": quantity,
                "order_type": order_type,
                "product": product,
                "variety": variety
            }
            
            if price:
                order_params["price"] = price
            if trigger_price:
                order_params["trigger_price"] = trigger_price
            
            order_id = self.kite.place_order(**order_params)
            
            logger.info(f"Order placed: {transaction_type} {quantity} {symbol} @ {order_type}")
            logger.info(f"Order ID: {order_id}")
            
            return order_id
        except KiteException as e:
            logger.error(f"Failed to place order: {e}")
            raise
    
    def modify_order(
        self,
        order_id: str,
        variety: str = "regular",
        quantity: Optional[int] = None,
        price: Optional[float] = None,
        order_type: Optional[str] = None,
        trigger_price: Optional[float] = None
    ) -> str:
        """
        Modify an existing order
        
        Args:
            order_id: Order ID to modify
            variety: Order variety
            quantity: New quantity
            price: New price
            order_type: New order type
            trigger_price: New trigger price
            
        Returns:
            str: Order ID
        """
        try:
            params = {"variety": variety, "order_id": order_id}
            
            if quantity:
                params["quantity"] = quantity
            if price:
                params["price"] = price
            if order_type:
                params["order_type"] = order_type
            if trigger_price:
                params["trigger_price"] = trigger_price
            
            order_id = self.kite.modify_order(**params)
            logger.info(f"Order modified: {order_id}")
            return order_id
        except KiteException as e:
            logger.error(f"Failed to modify order: {e}")
            raise
    
    def cancel_order(self, order_id: str, variety: str = "regular") -> str:
        """
        Cancel an order
        
        Args:
            order_id: Order ID to cancel
            variety: Order variety
            
        Returns:
            str: Order ID
        """
        try:
            order_id = self.kite.cancel_order(variety=variety, order_id=order_id)
            logger.info(f"Order cancelled: {order_id}")
            return order_id
        except KiteException as e:
            logger.error(f"Failed to cancel order: {e}")
            raise
    
    def get_orders(self) -> List[Dict]:
        """
        Get all orders for the day
        
        Returns:
            list: List of orders
        """
        try:
            orders = self.kite.orders()
            logger.info(f"Total orders: {len(orders)}")
            return orders
        except KiteException as e:
            logger.error(f"Failed to get orders: {e}")
            raise
    
    def get_order_history(self, order_id: str) -> List[Dict]:
        """
        Get order history
        
        Args:
            order_id: Order ID
            
        Returns:
            list: Order history
        """
        try:
            history = self.kite.order_history(order_id=order_id)
            return history
        except KiteException as e:
            logger.error(f"Failed to get order history: {e}")
            raise
    
    def get_quote(self, instruments: List[str]) -> Dict:
        """
        Get real-time quotes for instruments
        
        Args:
            instruments: List of instruments (e.g., ["NSE:RELIANCE", "NSE:TCS"])
            
        Returns:
            dict: Quote data
        """
        try:
            quotes = self.kite.quote(instruments)
            return quotes
        except KiteException as e:
            logger.error(f"Failed to get quotes: {e}")
            raise
    
    def get_ltp(self, instruments: List[str]) -> Dict:
        """
        Get last traded price for instruments
        
        Args:
            instruments: List of instruments
            
        Returns:
            dict: LTP data
        """
        try:
            ltp = self.kite.ltp(instruments)
            return ltp
        except KiteException as e:
            logger.error(f"Failed to get LTP: {e}")
            raise
    
    def get_historical_data(
        self,
        instrument_token: int,
        from_date: datetime,
        to_date: datetime,
        interval: str = "day"
    ) -> List[Dict]:
        """
        Get historical candle data
        
        Args:
            instrument_token: Instrument token
            from_date: Start date
            to_date: End date
            interval: minute, day, 3minute, 5minute, 10minute, 15minute, 30minute, 60minute
            
        Returns:
            list: Historical candle data
        """
        try:
            data = self.kite.historical_data(
                instrument_token=instrument_token,
                from_date=from_date,
                to_date=to_date,
                interval=interval
            )
            logger.info(f"Retrieved {len(data)} candles")
            return data
        except KiteException as e:
            logger.error(f"Failed to get historical data: {e}")
            raise
    
    def get_instruments(self, exchange: str = "NSE") -> List[Dict]:
        """
        Get list of all instruments for an exchange
        
        Args:
            exchange: Exchange name (NSE, BSE, NFO, etc.)
            
        Returns:
            list: List of instruments
        """
        try:
            instruments = self.kite.instruments(exchange=exchange)
            logger.info(f"Retrieved {len(instruments)} instruments for {exchange}")
            return instruments
        except KiteException as e:
            logger.error(f"Failed to get instruments: {e}")
            raise


# Global broker instance
zerodha_broker = None


def get_zerodha_broker() -> ZerodhaBroker:
    """Get or create Zerodha broker instance"""
    global zerodha_broker
    if zerodha_broker is None:
        zerodha_broker = ZerodhaBroker()
    return zerodha_broker
