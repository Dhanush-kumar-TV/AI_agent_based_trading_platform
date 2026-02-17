"""
FastAPI Application Entry Point
Antigravity AI Trading System
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
from datetime import datetime

from config import settings
from database import init_db, check_db_connection, check_redis_connection

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ============================================================================
# APPLICATION LIFESPAN
# ============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager
    Handles startup and shutdown events
    """
    # Startup
    logger.info("🚀 Starting Antigravity AI Trading System...")
    logger.info(f"Environment: {settings.environment}")
    logger.info(f"Trading Mode: {settings.trading_mode.upper()}")
    logger.info(f"Initial Capital: ${settings.initial_capital}")
    
    # Initialize database
    try:
        init_db()
        logger.info("✅ Database initialized")
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")
        raise
    
    # Check connections
    if not check_db_connection():
        raise Exception("Database connection failed")
    if not check_redis_connection():
        raise Exception("Redis connection failed")
    
    logger.info("✅ All connections established")
    logger.info("🎯 System ready for trading")
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down Antigravity AI Trading System...")


# ============================================================================
# FASTAPI APPLICATION
# ============================================================================

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Autonomous algorithmic trading system with AI-powered sentiment analysis",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# ============================================================================
# MIDDLEWARE
# ============================================================================

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# HEALTH CHECK ENDPOINTS
# ============================================================================

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "running",
        "trading_mode": settings.trading_mode,
        "timestamp": datetime.utcnow().isoformat()
    }


@app.get("/health")
async def health_check():
    """
    Health check endpoint
    Returns system status and connection health
    """
    db_healthy = check_db_connection()
    redis_healthy = check_redis_connection()
    
    status = "healthy" if (db_healthy and redis_healthy) else "unhealthy"
    
    return {
        "status": status,
        "timestamp": datetime.utcnow().isoformat(),
        "services": {
            "database": "up" if db_healthy else "down",
            "redis": "up" if redis_healthy else "down",
        },
        "trading_mode": settings.trading_mode,
        "environment": settings.environment
    }


@app.get("/api/v1/system/status")
async def system_status():
    """
    Detailed system status
    Returns configuration and operational metrics
    """
    return {
        "system": {
            "name": settings.app_name,
            "version": settings.app_version,
            "environment": settings.environment,
            "uptime": "N/A",  # TODO: Track uptime
        },
        "trading": {
            "mode": settings.trading_mode,
            "market": settings.market,
            "initial_capital": float(settings.initial_capital),
        },
        "risk_management": {
            "max_position_size_percent": settings.max_position_size_percent,
            "max_daily_loss_percent": settings.max_daily_loss_percent,
            "stop_loss_percent": settings.stop_loss_percent,
            "take_profit_percent": settings.take_profit_percent,
        },
        "connections": {
            "database": "connected" if check_db_connection() else "disconnected",
            "redis": "connected" if check_redis_connection() else "disconnected",
        },
        "timestamp": datetime.utcnow().isoformat()
    }


# ============================================================================
# WEBSOCKET CONNECTION MANAGER
# ============================================================================

class ConnectionManager:
    """Manages WebSocket connections for real-time updates"""
    
    def __init__(self):
        self.active_connections: list[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket connected. Total connections: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        logger.info(f"WebSocket disconnected. Total connections: {len(self.active_connections)}")
    
    async def send_personal_message(self, message: dict, websocket: WebSocket):
        await websocket.send_json(message)
    
    async def broadcast(self, message: dict):
        """Broadcast message to all connected clients"""
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting to client: {e}")


manager = ConnectionManager()


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time updates
    Sends: price updates, trade notifications, alerts
    """
    await manager.connect(websocket)
    try:
        while True:
            # Receive messages from client (if any)
            data = await websocket.receive_text()
            logger.debug(f"Received WebSocket message: {data}")
            
            # Echo back for now (will be replaced with actual data streaming)
            await manager.send_personal_message(
                {"type": "echo", "data": data, "timestamp": datetime.utcnow().isoformat()},
                websocket
            )
    except WebSocketDisconnect:
        manager.disconnect(websocket)


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": str(exc) if settings.environment == "development" else "An error occurred",
            "timestamp": datetime.utcnow().isoformat()
        }
    )


# ============================================================================
# API ROUTES (will be imported from separate modules)
# ============================================================================

# TODO: Import and include routers
# from api import trading_routes, dashboard_routes, admin_routes
# app.include_router(trading_routes.router, prefix="/api/v1/trading", tags=["Trading"])
# app.include_router(dashboard_routes.router, prefix="/api/v1/dashboard", tags=["Dashboard"])
# app.include_router(admin_routes.router, prefix="/api/v1/admin", tags=["Admin"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.environment == "development",
        log_level=settings.log_level.lower()
    )
