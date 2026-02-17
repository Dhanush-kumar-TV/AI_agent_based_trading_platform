"""
Paper Trading Portfolio Manager
Simulates trading with virtual money for testing
Tracks positions, P&L, and portfolio performance
"""

from sqlalchemy import Column, Integer, String, Numeric, DateTime, Boolean, Enum as SQLEnum
from sqlalchemy.sql import func
from datetime import datetime
from decimal import Decimal
from typing import Dict, List, Optional
import logging
import enum

from database import Base

logger = logging.getLogger(__name__)


class TransactionType(enum.Enum):
    """Transaction types"""
    BUY = "BUY"
    SELL = "SELL"
    DEPOSIT = "DEPOSIT"
    WITHDRAWAL = "WITHDRAWAL"


class OrderStatus(enum.Enum):
    """Order status"""
    PENDING = "PENDING"
    FILLED = "FILLED"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"


# ============================================================================
# DATABASE MODELS
# ============================================================================

class PaperAccount(Base):
    """Paper trading account"""
    __tablename__ = "paper_accounts"
    
    id = Column(Integer, primary_key=True, index=True)
    account_name = Column(String(100), unique=True, nullable=False)
    initial_balance = Column(Numeric(15, 2), nullable=False)
    current_balance = Column(Numeric(15, 2), nullable=False)
    total_deposits = Column(Numeric(15, 2), default=0)
    total_withdrawals = Column(Numeric(15, 2), default=0)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    is_active = Column(Boolean, default=True)


class PaperTransaction(Base):
    """Paper trading transactions"""
    __tablename__ = "paper_transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, nullable=False, index=True)
    transaction_type = Column(SQLEnum(TransactionType), nullable=False)
    symbol = Column(String(20), nullable=True)  # Null for deposits/withdrawals
    quantity = Column(Integer, nullable=True)
    price = Column(Numeric(10, 2), nullable=True)
    amount = Column(Numeric(15, 2), nullable=False)
    balance_after = Column(Numeric(15, 2), nullable=False)
    notes = Column(String(500), nullable=True)
    created_at = Column(DateTime, server_default=func.now(), index=True)


class PaperPosition(Base):
    """Current positions in paper trading account"""
    __tablename__ = "paper_positions"
    
    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, nullable=False, index=True)
    symbol = Column(String(20), nullable=False, index=True)
    quantity = Column(Integer, nullable=False)
    average_price = Column(Numeric(10, 2), nullable=False)
    current_price = Column(Numeric(10, 2), nullable=True)
    invested_amount = Column(Numeric(15, 2), nullable=False)
    current_value = Column(Numeric(15, 2), nullable=True)
    unrealized_pnl = Column(Numeric(15, 2), nullable=True)
    unrealized_pnl_percent = Column(Numeric(10, 2), nullable=True)
    opened_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class PaperTrade(Base):
    """Completed trades (closed positions)"""
    __tablename__ = "paper_trades"
    
    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, nullable=False, index=True)
    symbol = Column(String(20), nullable=False, index=True)
    
    # Entry
    entry_date = Column(DateTime, nullable=False)
    entry_price = Column(Numeric(10, 2), nullable=False)
    quantity = Column(Integer, nullable=False)
    entry_amount = Column(Numeric(15, 2), nullable=False)
    
    # Exit
    exit_date = Column(DateTime, nullable=False)
    exit_price = Column(Numeric(10, 2), nullable=False)
    exit_amount = Column(Numeric(15, 2), nullable=False)
    
    # P&L
    realized_pnl = Column(Numeric(15, 2), nullable=False)
    realized_pnl_percent = Column(Numeric(10, 2), nullable=False)
    
    # Duration
    holding_period_days = Column(Integer, nullable=False)
    
    # Result
    is_profitable = Column(Boolean, nullable=False)
    
    created_at = Column(DateTime, server_default=func.now())


class PortfolioSnapshot(Base):
    """Daily portfolio snapshots for performance tracking"""
    __tablename__ = "portfolio_snapshots"
    
    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, nullable=False, index=True)
    snapshot_date = Column(DateTime, nullable=False, index=True)
    
    # Portfolio values
    cash_balance = Column(Numeric(15, 2), nullable=False)
    invested_amount = Column(Numeric(15, 2), nullable=False)
    current_value = Column(Numeric(15, 2), nullable=False)
    total_portfolio_value = Column(Numeric(15, 2), nullable=False)
    
    # Performance
    unrealized_pnl = Column(Numeric(15, 2), nullable=False)
    realized_pnl = Column(Numeric(15, 2), nullable=False)
    total_pnl = Column(Numeric(15, 2), nullable=False)
    total_return_percent = Column(Numeric(10, 2), nullable=False)
    
    # Positions
    num_positions = Column(Integer, nullable=False)
    
    created_at = Column(DateTime, server_default=func.now())
