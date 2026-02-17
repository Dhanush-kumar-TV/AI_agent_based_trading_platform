"""
Paper Trading Manager
Handles virtual trading operations for testing
"""

from sqlalchemy.orm import Session
from decimal import Decimal
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import logging

from models.paper_trading import (
    PaperAccount, PaperTransaction, PaperPosition, PaperTrade,
    PortfolioSnapshot, TransactionType
)
from data_ingestion.market_data import get_market_data_fetcher
from database import get_db_context

logger = logging.getLogger(__name__)


class PaperTradingManager:
    """
    Manages paper trading operations
    
    Features:
    - Create/manage paper trading accounts
    - Execute buy/sell orders with virtual money
    - Track positions and P&L
    - Generate performance reports
    - Portfolio analysis
    """
    
    def __init__(self, db: Session):
        """Initialize paper trading manager"""
        self.db = db
        self.market_data = get_market_data_fetcher()
    
    # ========================================================================
    # ACCOUNT MANAGEMENT
    # ========================================================================
    
    def create_account(
        self,
        account_name: str,
        initial_balance: Decimal
    ) -> PaperAccount:
        """
        Create a new paper trading account
        
        Args:
            account_name: Name for the account
            initial_balance: Starting cash balance
            
        Returns:
            PaperAccount: Created account
        """
        account = PaperAccount(
            account_name=account_name,
            initial_balance=initial_balance,
            current_balance=initial_balance,
            total_deposits=initial_balance
        )
        
        self.db.add(account)
        self.db.commit()
        self.db.refresh(account)
        
        # Record initial deposit
        self._record_transaction(
            account_id=account.id,
            transaction_type=TransactionType.DEPOSIT,
            amount=initial_balance,
            balance_after=initial_balance,
            notes="Initial deposit"
        )
        
        logger.info(f"Created paper account '{account_name}' with ₹{initial_balance}")
        return account
    
    def add_funds(self, account_id: int, amount: Decimal) -> PaperAccount:
        """Add funds to account"""
        account = self.db.query(PaperAccount).filter_by(id=account_id).first()
        if not account:
            raise ValueError(f"Account {account_id} not found")
        
        account.current_balance += amount
        account.total_deposits += amount
        
        self._record_transaction(
            account_id=account_id,
            transaction_type=TransactionType.DEPOSIT,
            amount=amount,
            balance_after=account.current_balance,
            notes="Funds added"
        )
        
        self.db.commit()
        logger.info(f"Added ₹{amount} to account {account_id}")
        return account
    
    def get_account(self, account_id: int) -> Optional[PaperAccount]:
        """Get account by ID"""
        return self.db.query(PaperAccount).filter_by(id=account_id).first()
    
    # ========================================================================
    # TRADING OPERATIONS
    # ========================================================================
    
    def buy_stock(
        self,
        account_id: int,
        symbol: str,
        quantity: int,
        price: Optional[Decimal] = None
    ) -> Tuple[bool, str, Optional[PaperPosition]]:
        """
        Buy stock (open/add to position)
        
        Args:
            account_id: Account ID
            symbol: Stock symbol
            quantity: Number of shares
            price: Price per share (if None, uses current market price)
            
        Returns:
            (success, message, position)
        """
        account = self.get_account(account_id)
        if not account:
            return False, f"Account {account_id} not found", None
        
        # Get current price if not provided
        if price is None:
            quote = self.market_data.get_quote(symbol)
            if not quote:
                return False, f"Could not fetch price for {symbol}", None
            price = quote['last_price']
        
        # Calculate total cost
        total_cost = price * quantity
        
        # Check if sufficient funds
        if account.current_balance < total_cost:
            return False, f"Insufficient funds. Need ₹{total_cost}, have ₹{account.current_balance}", None
        
        # Deduct from balance
        account.current_balance -= total_cost
        
        # Check if position exists
        position = self.db.query(PaperPosition).filter_by(
            account_id=account_id,
            symbol=symbol
        ).first()
        
        if position:
            # Add to existing position (average price calculation)
            total_quantity = position.quantity + quantity
            total_invested = position.invested_amount + total_cost
            position.quantity = total_quantity
            position.average_price = total_invested / total_quantity
            position.invested_amount = total_invested
        else:
            # Create new position
            position = PaperPosition(
                account_id=account_id,
                symbol=symbol,
                quantity=quantity,
                average_price=price,
                invested_amount=total_cost
            )
            self.db.add(position)
        
        # Record transaction
        self._record_transaction(
            account_id=account_id,
            transaction_type=TransactionType.BUY,
            symbol=symbol,
            quantity=quantity,
            price=price,
            amount=total_cost,
            balance_after=account.current_balance,
            notes=f"Bought {quantity} shares of {symbol}"
        )
        
        self.db.commit()
        self.db.refresh(position)
        
        logger.info(f"BUY: {quantity} {symbol} @ ₹{price} = ₹{total_cost}")
        return True, f"Successfully bought {quantity} shares of {symbol}", position
    
    def sell_stock(
        self,
        account_id: int,
        symbol: str,
        quantity: int,
        price: Optional[Decimal] = None
    ) -> Tuple[bool, str, Optional[PaperTrade]]:
        """
        Sell stock (close/reduce position)
        
        Args:
            account_id: Account ID
            symbol: Stock symbol
            quantity: Number of shares
            price: Price per share (if None, uses current market price)
            
        Returns:
            (success, message, trade)
        """
        account = self.get_account(account_id)
        if not account:
            return False, f"Account {account_id} not found", None
        
        # Check if position exists
        position = self.db.query(PaperPosition).filter_by(
            account_id=account_id,
            symbol=symbol
        ).first()
        
        if not position:
            return False, f"No position found for {symbol}", None
        
        if position.quantity < quantity:
            return False, f"Insufficient shares. Have {position.quantity}, trying to sell {quantity}", None
        
        # Get current price if not provided
        if price is None:
            quote = self.market_data.get_quote(symbol)
            if not quote:
                return False, f"Could not fetch price for {symbol}", None
            price = quote['last_price']
        
        # Calculate proceeds
        total_proceeds = price * quantity
        
        # Calculate P&L for this sale
        cost_basis = position.average_price * quantity
        realized_pnl = total_proceeds - cost_basis
        realized_pnl_percent = (realized_pnl / cost_basis) * 100
        
        # Add proceeds to balance
        account.current_balance += total_proceeds
        
        # Create trade record
        holding_days = (datetime.now() - position.opened_at).days
        trade = PaperTrade(
            account_id=account_id,
            symbol=symbol,
            entry_date=position.opened_at,
            entry_price=position.average_price,
            quantity=quantity,
            entry_amount=cost_basis,
            exit_date=datetime.now(),
            exit_price=price,
            exit_amount=total_proceeds,
            realized_pnl=realized_pnl,
            realized_pnl_percent=realized_pnl_percent,
            holding_period_days=holding_days,
            is_profitable=realized_pnl > 0
        )
        self.db.add(trade)
        
        # Update or close position
        if position.quantity == quantity:
            # Close entire position
            self.db.delete(position)
        else:
            # Reduce position
            position.quantity -= quantity
            position.invested_amount -= cost_basis
        
        # Record transaction
        self._record_transaction(
            account_id=account_id,
            transaction_type=TransactionType.SELL,
            symbol=symbol,
            quantity=quantity,
            price=price,
            amount=total_proceeds,
            balance_after=account.current_balance,
            notes=f"Sold {quantity} shares of {symbol}. P&L: ₹{realized_pnl} ({realized_pnl_percent:+.2f}%)"
        )
        
        self.db.commit()
        self.db.refresh(trade)
        
        logger.info(f"SELL: {quantity} {symbol} @ ₹{price} = ₹{total_proceeds} | P&L: ₹{realized_pnl} ({realized_pnl_percent:+.2f}%)")
        return True, f"Successfully sold {quantity} shares of {symbol}. P&L: ₹{realized_pnl} ({realized_pnl_percent:+.2f}%)", trade
    
    # ========================================================================
    # PORTFOLIO MANAGEMENT
    # ========================================================================
    
    def update_positions(self, account_id: int):
        """Update current prices and P&L for all positions"""
        positions = self.db.query(PaperPosition).filter_by(account_id=account_id).all()
        
        for position in positions:
            quote = self.market_data.get_quote(position.symbol)
            if quote:
                position.current_price = quote['last_price']
                position.current_value = position.current_price * position.quantity
                position.unrealized_pnl = position.current_value - position.invested_amount
                position.unrealized_pnl_percent = (position.unrealized_pnl / position.invested_amount) * 100
        
        self.db.commit()
    
    def get_portfolio_summary(self, account_id: int) -> Dict:
        """
        Get comprehensive portfolio summary
        
        Returns:
            dict: Portfolio metrics and performance
        """
        account = self.get_account(account_id)
        if not account:
            return {}
        
        # Update positions with current prices
        self.update_positions(account_id)
        
        # Get all positions
        positions = self.db.query(PaperPosition).filter_by(account_id=account_id).all()
        
        # Calculate portfolio metrics
        total_invested = sum(p.invested_amount for p in positions)
        total_current_value = sum(p.current_value or 0 for p in positions)
        unrealized_pnl = sum(p.unrealized_pnl or 0 for p in positions)
        
        # Get realized P&L from closed trades
        trades = self.db.query(PaperTrade).filter_by(account_id=account_id).all()
        realized_pnl = sum(t.realized_pnl for t in trades)
        
        # Total portfolio value
        total_portfolio_value = account.current_balance + total_current_value
        
        # Overall return
        total_pnl = realized_pnl + unrealized_pnl
        total_return_percent = (total_pnl / account.initial_balance) * 100 if account.initial_balance > 0 else 0
        
        # Win rate
        winning_trades = [t for t in trades if t.is_profitable]
        win_rate = (len(winning_trades) / len(trades) * 100) if trades else 0
        
        return {
            'account_name': account.account_name,
            'initial_balance': float(account.initial_balance),
            'current_balance': float(account.current_balance),
            'total_invested': float(total_invested),
            'current_value': float(total_current_value),
            'total_portfolio_value': float(total_portfolio_value),
            'unrealized_pnl': float(unrealized_pnl),
            'realized_pnl': float(realized_pnl),
            'total_pnl': float(total_pnl),
            'total_return_percent': float(total_return_percent),
            'num_positions': len(positions),
            'num_trades': len(trades),
            'win_rate': float(win_rate),
            'positions': [
                {
                    'symbol': p.symbol,
                    'quantity': p.quantity,
                    'average_price': float(p.average_price),
                    'current_price': float(p.current_price or 0),
                    'invested': float(p.invested_amount),
                    'current_value': float(p.current_value or 0),
                    'pnl': float(p.unrealized_pnl or 0),
                    'pnl_percent': float(p.unrealized_pnl_percent or 0)
                }
                for p in positions
            ]
        }
    
    # ========================================================================
    # HELPER METHODS
    # ========================================================================
    
    def _record_transaction(
        self,
        account_id: int,
        transaction_type: TransactionType,
        amount: Decimal,
        balance_after: Decimal,
        symbol: Optional[str] = None,
        quantity: Optional[int] = None,
        price: Optional[Decimal] = None,
        notes: Optional[str] = None
    ):
        """Record a transaction"""
        transaction = PaperTransaction(
            account_id=account_id,
            transaction_type=transaction_type,
            symbol=symbol,
            quantity=quantity,
            price=price,
            amount=amount,
            balance_after=balance_after,
            notes=notes
        )
        self.db.add(transaction)


def get_paper_trading_manager(db: Session) -> PaperTradingManager:
    """Get paper trading manager instance"""
    return PaperTradingManager(db)
