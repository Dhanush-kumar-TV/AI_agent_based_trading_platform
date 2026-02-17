"""
Database configuration and session management
SQLAlchemy setup with PostgreSQL and TimescaleDB
"""

from sqlalchemy import create_engine, event
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
from contextlib import contextmanager
from typing import Generator
import logging

from config import settings

# Configure logging
logger = logging.getLogger(__name__)

# Create SQLAlchemy engine
engine = create_engine(
    settings.database_url,
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,  # Verify connections before using
    pool_recycle=3600,  # Recycle connections after 1 hour
    echo=settings.log_level == "DEBUG",  # Log SQL queries in debug mode
)

# Create session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base class for all models
Base = declarative_base()


# ============================================================================
# DATABASE SESSION MANAGEMENT
# ============================================================================

def get_db() -> Generator[Session, None, None]:
    """
    Dependency for FastAPI routes to get database session
    
    Usage:
        @app.get("/endpoint")
        def endpoint(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def get_db_context():
    """
    Context manager for database session
    
    Usage:
        with get_db_context() as db:
            ...
    """
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


# ============================================================================
# TIMESCALEDB SETUP
# ============================================================================

def setup_timescaledb():
    """
    Initialize TimescaleDB extension and create hypertables for time-series data
    This should be called during application startup
    """
    from sqlalchemy import text
    
    # Only setup TimescaleDB if using PostgreSQL
    if "postgresql" not in str(engine.url):
        logger.info("Skipping TimescaleDB setup (not using PostgreSQL)")
        return
    
    with engine.connect() as conn:
        try:
            # Enable TimescaleDB extension
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE;"))
            conn.commit()
            logger.info("TimescaleDB extension enabled")
            
            # Hypertables will be created after models are defined
            # See models/market_data.py for hypertable creation
            
        except Exception as e:
            logger.error(f"Error setting up TimescaleDB: {e}")
            raise


def create_hypertable(table_name: str, time_column: str = "timestamp"):
    """
    Convert a regular table to a TimescaleDB hypertable
    
    Args:
        table_name: Name of the table to convert
        time_column: Name of the timestamp column (default: 'timestamp')
    """
    from sqlalchemy import text
    
    with engine.connect() as conn:
        try:
            # Check if table is already a hypertable
            check_query = text("""
                SELECT * FROM timescaledb_information.hypertables 
                WHERE hypertable_name = :table_name
            """)
            result = conn.execute(check_query, {"table_name": table_name})
            
            if result.fetchone() is None:
                # Create hypertable
                create_query = text(f"""
                    SELECT create_hypertable(
                        '{table_name}', 
                        '{time_column}',
                        if_not_exists => TRUE,
                        migrate_data => TRUE
                    );
                """)
                conn.execute(create_query)
                conn.commit()
                logger.info(f"Created hypertable for {table_name}")
            else:
                logger.info(f"Hypertable {table_name} already exists")
                
        except Exception as e:
            logger.error(f"Error creating hypertable for {table_name}: {e}")
            # Don't raise - table can still function as regular table


# ============================================================================
# DATABASE INITIALIZATION
# ============================================================================

def init_db():
    """
    Initialize database: create all tables and set up TimescaleDB
    This should be called during application startup
    """
    try:
        # Import all models to register them with Base
        # Import available models
        from models import paper_trading
        # from models import market_data, news, trades, alerts
        
        # Create all tables
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
        
        # Setup TimescaleDB
        setup_timescaledb()
        
        # Create hypertables for time-series data (skip for now as models are missing)
        # create_hypertable("stock_prices", "timestamp")
        # create_hypertable("technical_indicators", "timestamp")
        # create_hypertable("news_articles", "published_at")
        
        logger.info("Database initialization completed")
        
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        raise


# ============================================================================
# REDIS CONNECTION
# ============================================================================

import redis
from redis.connection import ConnectionPool

# Create Redis connection pool
redis_pool = ConnectionPool.from_url(
    settings.redis_url,
    max_connections=50,
    decode_responses=True
)

# Redis client
redis_client = redis.Redis(connection_pool=redis_pool)


def get_redis():
    """Get Redis client instance"""
    return redis_client


# ============================================================================
# DATABASE UTILITIES
# ============================================================================

def check_db_connection() -> bool:
    """
    Check if database connection is working
    
    Returns:
        bool: True if connection is successful
    """
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        return False


def check_redis_connection() -> bool:
    """
    Check if Redis connection is working
    
    Returns:
        bool: True if connection is successful
    """
    try:
        redis_client.ping()
        return True
    except Exception as e:
        logger.error(f"Redis connection failed: {e}")
        return False
