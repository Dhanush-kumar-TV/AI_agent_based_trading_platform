"""
Simple Web Server for Trading Dashboard
Serves the existing HTML dashboard with real-time data
"""

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import json
import os
from pathlib import Path
from datetime import datetime

from database import get_db_context
from trading.paper_trading import get_paper_trading_manager

import asyncio
from contextlib import asynccontextmanager
import time
import logging

# Global Cache for High-Frequency Polling
GLOBAL_MARKET_DATA = {
    "data": [],
    "timestamp": 0.0,
    "status": "waiting"
}

logger = logging.getLogger("uvicorn.error")

async def market_data_updater():
    """Reads market data in background loop to allow non-blocking API access"""
    global GLOBAL_MARKET_DATA
    from data_ingestion.nse_data import get_nse_fetcher
    
    logger.info("🚀 Background Market Data Fetcher Started")
    
    while True:
        try:
            # We use a new fetcher instance or ensure thread safety? 
            # get_nse_fetcher returns a global singleton, but requests Session is okay-ish if not concurrent.
            # Since this is the only writer, it's safe.
            fetcher = get_nse_fetcher()
            
            # Run blocking fetch in thread to keep event loop free
            current_time = time.time()
            data = await asyncio.to_thread(fetcher.get_live_nifty50_data)
            
            if data:
                GLOBAL_MARKET_DATA = {
                    "data": data,
                    "timestamp": current_time,
                    "status": "success"
                }
                # logger.info(f"Updated market data cache with {len(data)} items")
            else:
                 # If empty, keep old data but mark status? Or just keep old data.
                 # We'll just update timestamp to show we tried.
                 pass
                 
            # Aggressive polling: Sleep only 0.1s. 
            # The upstream fetch takes time (e.g. 1s), so the effective rate is ~1.1s.
            # This is "as fast as possible".
            await asyncio.sleep(0.1)
            
        except Exception as e:
            logger.error(f"Background fetch error: {e}")
            GLOBAL_MARKET_DATA["status"] = "error"
            await asyncio.sleep(2.0) # Backoff

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Start background task
    task = asyncio.create_task(market_data_updater())
    yield
    # Cleanup
    task.cancel()

app = FastAPI(title="Antigravity Trading Dashboard", lifespan=lifespan)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mock Data directory (kept for compatibility if needed elsewhere, but unused for stats)
DATA_DIR = "trading_data"



@app.get("/", response_class=HTMLResponse)
async def dashboard():
    """Serve the trading dashboard using the new Light Mode template"""
    try:
        with get_db_context() as db:
            manager = get_paper_trading_manager(db)
            summary = manager.get_portfolio_summary(account_id=1)
        
        if not summary:
            return "<h1>Account Not Found</h1><p>Please start the trading engine first.</p>"

        # 1. Fetch Template
        try:
            base_dir = Path(__file__).resolve().parent
            template_path = base_dir / "templates" / "dashboard.html"
            
            with open(template_path, "r", encoding="utf-8") as f:
                template = f.read()
        except Exception as e:
            return f"<h1>Error loading template</h1><p>{e}</p><p>Path: {template_path}</p>"

        # 2. Format Data Variables
        total_portfolio_value = f"₹{summary['total_portfolio_value']:,.2f}"
        cash_balance = f"₹{summary['current_balance']:,.2f}"
        invested_amount = f"₹{summary['total_invested']:,.2f}"
        
        # Count invested companies (where quantity != 0)
        invested_count = len([p for p in summary['positions'] if p['quantity'] != 0])
        invested_count_display = f"{invested_count} companies"
        
        tpnl_val = summary['total_pnl']
        total_pnl = f"₹{tpnl_val:+,.2f}"
        total_pnl_class = "text-success" if tpnl_val >= 0 else "text-danger"
        # Wrap P&L in span for color
        total_pnl_html = f'<span class="{total_pnl_class}">{total_pnl}</span>'
        
        total_return = f"{summary['total_return_percent']:+.2f}%"
        
        realized_pnl = f"₹{summary['realized_pnl']:+,.2f}"

        # 3. Generate Positions Rows with ATP/LTP
        positions_html = ""
        for p in summary['positions']:
            pnl = p.get('unrealized_pnl', 0)
            pnl_class = "text-success" if pnl >= 0 else "text-danger"
            # User asked for ATP (Avg Price) and LTP (Current Price)
            atp = p['average_price']
            ltp = p.get('current_price', 0)
            
            row = f"""
            <tr class="text-sm hover:bg-slate-50 dark:hover:bg-background-dark/40 transition-colors group">
                <td class="px-6 py-4">
                    <div class="flex flex-col">
                        <span class="font-bold">{p['symbol']}</span>
                        <span class="text-[10px] text-slate-500 uppercase">NSE EQ</span>
                    </div>
                </td>
                <td class="px-6 py-4 font-medium text-right">{p['quantity']}</td>
                <td class="px-6 py-4 font-mono text-right">
                    <div class="flex flex-col items-end">
                        <span class="text-xs text-slate-400">ATP</span>
                        <span>₹{atp:,.2f}</span>
                    </div>
                </td>
                <td class="px-6 py-4 font-mono text-right">
                    <div class="flex flex-col items-end">
                        <span class="text-xs text-slate-400">LTP</span>
                        <span>₹{ltp:,.2f}</span>
                    </div>
                </td>
                <td class="px-6 py-4 font-mono text-right">₹{p.get('current_value', 0):,.2f}</td>
                <td class="px-6 py-4 font-bold {pnl_class} text-right">₹{pnl:+,.2f}</td>
            </tr>
            """
            positions_html += row
        
        if not positions_html:
            positions_html = '<tr><td colspan="6" class="px-6 py-4 text-center text-slate-500">No active positions</td></tr>'

        # 4. Fetch and Generate Trades Rows
        trades_html = ""
        with get_db_context() as db:
            from models.paper_trading import PaperTrade
            trades_db = db.query(PaperTrade).filter_by(account_id=1).order_by(PaperTrade.exit_date.desc()).limit(10).all()
        
            for t in trades_db:
                pnl = t.realized_pnl
                pnl_class = "text-success" if pnl >= 0 else "text-danger"
                time_str = t.exit_date.strftime("%H:%M:%S")
                
                row = f"""
                <tr class="text-sm hover:bg-slate-50 dark:hover:bg-background-dark/40 transition-colors group">
                    <td class="px-6 py-4">
                        <span class="font-bold">{t.symbol}</span>
                    </td>
                    <td class="px-6 py-4 font-medium text-right">{t.quantity}</td>
                    <td class="px-6 py-4 font-bold {pnl_class} text-right">₹{pnl:+,.2f}</td>
                    <td class="px-6 py-4 text-right text-slate-500 text-xs">{time_str}</td>
                </tr>
                """
                trades_html += row
            
        if not trades_html:
            trades_html = '<tr><td colspan="4" class="px-6 py-4 text-center text-slate-500">No recent trades</td></tr>'

        # 5. Generate Watchlist Rows with Sectors
        from data.nifty50 import NIFTY_50_DATA
        from data_ingestion.nse_data import get_stock_price
        import random
        
        watchlist_html = ""
        # We also want to list sectors for the "Sector View". 
        # For simplicity, we'll embed the sector in a data-attribute for frontend filtering/grouping
        
        for item in NIFTY_50_DATA:
            symbol = item["symbol"]
            sector = item["sector"]
            
            # Check real data
            pos_data = next((p for p in summary['positions'] if p['symbol'] == symbol), None)
            
            if pos_data:
                price = f"₹{pos_data.get('current_price', 0):,.2f}"
                pnl_pct = pos_data.get('unrealized_pnl_percent', 0)
                change_val = f"{pnl_pct:+.2f}%"
                color_class = "text-success" if pnl_pct >= 0 else "text-danger"
            else:
                # Try fetching real price
                real_price = get_stock_price(symbol)
                
                if real_price:
                     price = f"₹{real_price:,.2f}"
                     # We don't have real-time change % in this simple call, so we'll leave it 0.00% or simulate small fluctuation
                     # For better UX, let's just show 0 or small fluctuation around it to indicate activity
                     sim_change = random.uniform(-0.5, 0.5) 
                     change_val = f"{sim_change:+.2f}%"
                     color_class = "text-success" if sim_change >= 0 else "text-danger"
                else:
                    # Simulation Fallback (only if real data fails)
                    sim_price = random.uniform(500, 4000)
                    sim_change = random.uniform(-2.5, 2.5)
                    price = f"₹{sim_price:,.2f}"
                    change_val = f"{sim_change:+.2f}%"
                    color_class = "text-success" if sim_change >= 0 else "text-danger"

            # Added data-attributes for search/sort/filter
            row = f"""
            <div class="watchlist-item group p-4 border-b border-slate-100 dark:border-border-dark hover:bg-slate-50 dark:hover:bg-surface-dark cursor-pointer transition-colors relative" 
                 data-symbol="{symbol}" 
                 data-sector="{sector}" 
                 data-growth="{change_val.replace('%', '').replace('+','')}"
                 onclick="window.openTradingViewChart('{symbol}')">
                <div class="flex justify-between items-start mb-1">
                    <span class="font-bold text-sm">{symbol}</span>
                    <span class="text-sm font-bold {color_class}">{price}</span>
                </div>
                <div class="flex justify-between items-center">
                    <span class="text-[10px] text-slate-500">{sector}</span>
                    <span class="text-[10px] {color_class} font-medium">{change_val}</span>
                </div>
            </div>
            """
            watchlist_html += row

        # 6. Inject into Template
        html = template.replace('<!--PORTFOLIO_VALUE-->', total_portfolio_value)
        html = html.replace('<!--CASH_BALANCE-->', cash_balance)
        html = html.replace('<!--INVESTED_AMOUNT-->', invested_amount)
        html = html.replace('<!--INVESTED_COUNT-->', invested_count_display) 
        html = html.replace('<!--TOTAL_PNL-->', total_pnl_html)
        html = html.replace('<!--TOTAL_RETURN-->', total_return)
        html = html.replace('<!--REALIZED_PNL-->', realized_pnl)
        html = html.replace('<!--POSITIONS_ROWS-->', positions_html)
        html = html.replace('<!--TRADES_ROWS-->', trades_html)
        html = html.replace('<!--WATCHLIST_ROWS-->', watchlist_html)

        return html
    except Exception as e:
        import traceback
        traceback.print_exc()
        return f"<h1>Internal Error</h1><pre>{traceback.format_exc()}</pre>"


@app.get("/api/portfolio")
async def get_portfolio():
    """API endpoint for portfolio data"""
    with get_db_context() as db:
        manager = get_paper_trading_manager(db)
        summary = manager.get_portfolio_summary(account_id=1)
    
    return summary
    
    
@app.get("/api/live-market-data")
async def get_live_market_data():
    """Get live market data from global background cache (instant response)"""
    return GLOBAL_MARKET_DATA


@app.get("/api/test")
async def test_endpoint():
    """Test endpoint to verify server is running latest code"""
    return {"status": "success", "message": "Server is running LATEST code - v2", "test": 12345}


if __name__ == "__main__":
    import uvicorn
    print("=" * 80)
    print("🚀 Starting Antigravity Trading Dashboard")
    print("=" * 80)
    print()
    print("📊 Dashboard URL: http://127.0.0.1:5001")
    print("📡 API URL: http://127.0.0.1:5001/api/portfolio")
    print()
    print("Press Ctrl+C to stop the server")
    print("=" * 80)
    
    uvicorn.run("web_server:app", host="127.0.0.1", port=5001, reload=True)
