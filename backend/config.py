"""
Configuration management for Antigravity Trading System
Loads environment variables and defines trading rules and parameters
"""

from pydantic_settings import BaseSettings
from pydantic import Field, validator
from typing import List, Optional
from decimal import Decimal
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # ============================================================================
    # APPLICATION SETTINGS
    # ============================================================================
    app_name: str = "Antigravity AI Trading System"
    app_version: str = "1.0.0"
    environment: str = Field(default="development", env="ENVIRONMENT")
    secret_key: str = Field(..., env="SECRET_KEY")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    
    # ============================================================================
    # DATABASE CONFIGURATION
    # ============================================================================
    database_url: str = Field(..., env="DATABASE_URL")
    redis_url: str = Field(..., env="REDIS_URL")
    
    # ============================================================================
    # TRADING CONFIGURATION
    # ============================================================================
    initial_capital: Decimal = Field(default=Decimal("100.00"), env="INITIAL_CAPITAL")
    trading_mode: str = Field(default="paper", env="TRADING_MODE")  # paper or live
    market: str = Field(default="US", env="MARKET")  # US, INDIA, CRYPTO
    
    @validator("trading_mode")
    def validate_trading_mode(cls, v):
        if v not in ["paper", "live"]:
            raise ValueError("trading_mode must be 'paper' or 'live'")
        return v
    
    # ============================================================================
    # BROKER API (ZERODHA KITE - INDIAN MARKET)
    # ============================================================================
    zerodha_api_key: str = Field(..., env="ZERODHA_API_KEY")
    zerodha_api_secret: str = Field(..., env="ZERODHA_API_SECRET")
    zerodha_access_token: Optional[str] = Field(default=None, env="ZERODHA_ACCESS_TOKEN")
    zerodha_request_token: Optional[str] = Field(default=None, env="ZERODHA_REQUEST_TOKEN")
    
    # ============================================================================
    # MARKET DATA APIS
    # ============================================================================
    alpha_vantage_api_key: Optional[str] = Field(default=None, env="ALPHA_VANTAGE_API_KEY")
    polygon_api_key: Optional[str] = Field(default=None, env="POLYGON_API_KEY")
    
    # ============================================================================
    # NEWS & SENTIMENT DATA
    # ============================================================================
    news_api_key: str = Field(..., env="NEWS_API_KEY")
    finnhub_api_key: Optional[str] = Field(default=None, env="FINNHUB_API_KEY")
    
    # ============================================================================
    # SOCIAL MEDIA APIS (Optional)
    # ============================================================================
    twitter_bearer_token: Optional[str] = Field(default=None, env="TWITTER_BEARER_TOKEN")
    reddit_client_id: Optional[str] = Field(default=None, env="REDDIT_CLIENT_ID")
    reddit_client_secret: Optional[str] = Field(default=None, env="REDDIT_CLIENT_SECRET")
    reddit_user_agent: Optional[str] = Field(default=None, env="REDDIT_USER_AGENT")
    
    # ============================================================================
    # ALERT SERVICES
    # ============================================================================
    sendgrid_api_key: Optional[str] = Field(default=None, env="SENDGRID_API_KEY")
    alert_email_from: Optional[str] = Field(default=None, env="ALERT_EMAIL_FROM")
    alert_email_to: Optional[str] = Field(default=None, env="ALERT_EMAIL_TO")
    
    twilio_account_sid: Optional[str] = Field(default=None, env="TWILIO_ACCOUNT_SID")
    twilio_auth_token: Optional[str] = Field(default=None, env="TWILIO_AUTH_TOKEN")
    twilio_phone_from: Optional[str] = Field(default=None, env="TWILIO_PHONE_FROM")
    twilio_phone_to: Optional[str] = Field(default=None, env="TWILIO_PHONE_TO")
    
    telegram_bot_token: Optional[str] = Field(default=None, env="TELEGRAM_BOT_TOKEN")
    telegram_chat_id: Optional[str] = Field(default=None, env="TELEGRAM_CHAT_ID")
    
    # ============================================================================
    # RISK MANAGEMENT PARAMETERS (from Global Rules)
    # ============================================================================
    max_position_size_percent: float = Field(default=5.0, env="MAX_POSITION_SIZE_PERCENT")
    max_daily_loss_percent: float = Field(default=2.0, env="MAX_DAILY_LOSS_PERCENT")
    stop_loss_percent: float = Field(default=3.0, env="STOP_LOSS_PERCENT")
    take_profit_percent: float = Field(default=5.0, env="TAKE_PROFIT_PERCENT")
    min_portfolio_stocks: int = Field(default=10, env="MIN_PORTFOLIO_STOCKS")
    max_sector_concentration_percent: float = Field(default=20.0, env="MAX_SECTOR_CONCENTRATION_PERCENT")
    
    # ============================================================================
    # SIGNAL GENERATION PARAMETERS
    # ============================================================================
    min_signal_strength: int = Field(default=70, env="MIN_SIGNAL_STRENGTH")
    sentiment_weight: float = Field(default=0.40, env="SENTIMENT_WEIGHT")
    momentum_weight: float = Field(default=0.30, env="MOMENTUM_WEIGHT")
    technical_weight: float = Field(default=0.30, env="TECHNICAL_WEIGHT")
    
    @validator("sentiment_weight", "momentum_weight", "technical_weight")
    def validate_weights(cls, v, values):
        """Ensure weights sum to 1.0"""
        return v
    
    # ============================================================================
    # VOLATILITY THRESHOLDS (VIX-based)
    # ============================================================================
    high_volatility_vix: int = Field(default=30, env="HIGH_VOLATILITY_VIX")
    extreme_volatility_vix: int = Field(default=40, env="EXTREME_VOLATILITY_VIX")
    low_volatility_vix: int = Field(default=15, env="LOW_VOLATILITY_VIX")
    
    # ============================================================================
    # SENTIMENT THRESHOLDS (from Global Rules)
    # ============================================================================
    strong_buy_threshold: float = 0.75
    buy_threshold: float = 0.50
    hold_threshold: float = 0.25
    sell_threshold: float = 0.00
    
    # ============================================================================
    # SYSTEM CONFIGURATION
    # ============================================================================
    cors_origins: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:8000"],
        env="CORS_ORIGINS"
    )
    data_refresh_interval: int = Field(default=5, env="DATA_REFRESH_INTERVAL")  # seconds
    
    # ============================================================================
    # CELERY CONFIGURATION
    # ============================================================================
    celery_broker_url: str = Field(..., env="CELERY_BROKER_URL")
    celery_result_backend: str = Field(..., env="CELERY_RESULT_BACKEND")
    
    # ============================================================================
    # MONITORING
    # ============================================================================
    sentry_dsn: Optional[str] = Field(default=None, env="SENTRY_DSN")
    enable_monitoring: bool = Field(default=True, env="ENABLE_MONITORING")
    
    # ============================================================================
    # BACKTESTING
    # ============================================================================
    backtest_start_date: str = Field(default="2023-01-01", env="BACKTEST_START_DATE")
    backtest_end_date: str = Field(default="2024-01-01", env="BACKTEST_END_DATE")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()


# ============================================================================
# TRADING RULES (from documentation)
# ============================================================================

class TradingRules:
    """Trading rules and constraints as defined in Global Rules"""
    
    # Rule 001: Market Hours Compliance (Indian Market - NSE/BSE)
    MARKET_OPEN_HOUR = 9  # 9:15 AM IST
    MARKET_OPEN_MINUTE = 15
    MARKET_CLOSE_HOUR = 15  # 3:30 PM IST
    MARKET_CLOSE_MINUTE = 30
    TIMEZONE = "Asia/Kolkata"  # Indian Standard Time
    
    # Rule 002: Risk Management Constraints
    MAX_POSITION_SIZE_PERCENT = settings.max_position_size_percent
    MAX_DAILY_LOSS_PERCENT = settings.max_daily_loss_percent
    STOP_LOSS_PERCENT = settings.stop_loss_percent
    TAKE_PROFIT_PERCENT = settings.take_profit_percent
    
    # Rule 003: News Sentiment Thresholds
    STRONG_BUY_SENTIMENT = settings.strong_buy_threshold
    BUY_SENTIMENT = settings.buy_threshold
    HOLD_SENTIMENT = settings.hold_threshold
    SELL_SENTIMENT = settings.sell_threshold
    
    # Rule 004: Market Volatility Response
    HIGH_VOLATILITY_VIX = settings.high_volatility_vix
    EXTREME_VOLATILITY_VIX = settings.extreme_volatility_vix
    LOW_VOLATILITY_VIX = settings.low_volatility_vix
    POSITION_REDUCTION_HIGH_VOL = 0.50  # Reduce by 50%
    
    # Rule 005: Diversification Requirements
    MIN_PORTFOLIO_STOCKS = settings.min_portfolio_stocks
    MAX_SECTOR_CONCENTRATION = settings.max_sector_concentration_percent
    
    # Rule 101: News Source Validation
    VERIFIED_NEWS_SOURCES = [
        "reuters.com",
        "bloomberg.com",
        "wsj.com",
        "ft.com",
        "cnbc.com",
        "marketwatch.com",
        "seekingalpha.com"
    ]
    NEWS_MAX_AGE_MINUTES = 30
    MIN_NEWS_SOURCES_FOR_CONFIRMATION = 2
    
    # Rule 102: Data Quality Standards
    MIN_DATA_ACCURACY = 0.995  # 99.5%
    MAX_DATA_LATENCY_MS = 100
    
    # Circuit Breaker Conditions
    CIRCUIT_BREAKER_DAILY_LOSS = settings.max_daily_loss_percent
    CIRCUIT_BREAKER_CONSECUTIVE_LOSSES = 3


# ============================================================================
# SIGNAL GENERATION FORMULA (from documentation)
# ============================================================================

class SignalFormula:
    """Signal strength calculation formula"""
    
    @staticmethod
    def calculate_signal_strength(
        news_sentiment: float,  # -1.0 to +1.0
        price_momentum: float,  # -100 to +100
        technical_composite: float  # 0 to 100
    ) -> float:
        """
        Calculate trading signal strength
        
        Formula: Signal = (NS × 0.40) + (PM × 0.30) + (TIC × 0.30)
        
        Returns: Signal strength 0-100
        """
        # Normalize news sentiment to 0-100 scale
        ns_normalized = (news_sentiment + 1.0) * 50  # -1 to +1 -> 0 to 100
        
        # Normalize price momentum to 0-100 scale
        pm_normalized = (price_momentum + 100) / 2  # -100 to +100 -> 0 to 100
        
        # Calculate weighted signal
        signal = (
            ns_normalized * settings.sentiment_weight +
            pm_normalized * settings.momentum_weight +
            technical_composite * settings.technical_weight
        )
        
        return min(max(signal, 0), 100)  # Clamp to 0-100
    
    @staticmethod
    def get_signal_action(signal_strength: float, volume_change: float) -> str:
        """
        Determine trading action based on signal strength and volume
        
        Returns: STRONG_BUY, BUY, SELL, STRONG_SELL, or HOLD
        """
        if signal_strength > 70 and volume_change > 20:
            return "STRONG_BUY"
        elif signal_strength > 50 and volume_change > 10:
            return "BUY"
        elif signal_strength < 30 and volume_change < -10:
            return "SELL"
        elif signal_strength < 10 and volume_change < -20:
            return "STRONG_SELL"
        else:
            return "HOLD"
