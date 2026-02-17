-- Initialize database for Antigravity Trading System
-- This script runs automatically when PostgreSQL container starts

-- Enable TimescaleDB extension
CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE;

-- Create custom types
CREATE TYPE trading_action AS ENUM ('BUY', 'SELL', 'HOLD', 'STRONG_BUY', 'STRONG_SELL');
CREATE TYPE order_status AS ENUM ('PENDING', 'FILLED', 'PARTIALLY_FILLED', 'CANCELLED', 'REJECTED');
CREATE TYPE alert_level AS ENUM ('INFO', 'WARNING', 'CRITICAL');
CREATE TYPE alert_channel AS ENUM ('EMAIL', 'SMS', 'PUSH', 'TELEGRAM', 'SLACK');

-- Log initialization
DO $$
BEGIN
    RAISE NOTICE 'Initializing Antigravity Trading System database...';
END $$;
