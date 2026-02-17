"""
News Ingestion Module
Fetches latest financial news for sentiment analysis
"""

import os
import requests
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from config import settings

logger = logging.getLogger(__name__)

class NewsFetcher:
    """
    Fetches news from various sources
    Primary source: NewsAPI.org
    """
    
    def __init__(self):
        """Initialize news fetcher"""
        self.api_key = settings.news_api_key
        self.base_url = "https://newsapi.org/v2/everything"
        logger.info("News fetcher initialized")

    def get_latest_news(self, symbol: str, limit: int = 5) -> List[Dict]:
        """
        Fetch latest news for a specific stock symbol
        
        Args:
            symbol: Stock symbol
            limit: Number of headlines to fetch
            
        Returns:
            List[Dict]: List of news articles
        """
        if not self.api_key or "dummy" in self.api_key.lower():
            logger.warning(f"Using mock news for {symbol} (No valid NewsAPI key)")
            return self._get_mock_news(symbol, limit)

        try:
            # Search for symbol in Indian context
            query = f"({symbol} OR \"{symbol}\") AND (NSE OR BSE OR India OR stock)"
            params = {
                'q': query,
                'sortBy': 'publishedAt',
                'language': 'en',
                'pageSize': limit,
                'apiKey': self.api_key
            }
            
            response = requests.get(self.base_url, params=params)
            data = response.json()
            
            if data['status'] != 'ok':
                logger.error(f"NewsAPI error: {data.get('message', 'Unknown error')}")
                return self._get_mock_news(symbol, limit)
                
            articles = []
            for item in data.get('articles', []):
                articles.append({
                    'title': item['title'],
                    'description': item.get('description', ''),
                    'source': item['source']['name'],
                    'url': item['url'],
                    'published_at': item['publishedAt']
                })
            
            logger.info(f"Fetched {len(articles)} news articles for {symbol}")
            return articles

        except Exception as e:
            logger.error(f"Failed to fetch news for {symbol}: {e}")
            return self._get_mock_news(symbol, limit)

    def _get_mock_news(self, symbol: str, limit: int = 5) -> List[Dict]:
        """Generate mock news for testing"""
        # A mix of positive, negative, and neutral mock news
        mock_templates = [
            f"{symbol} reports record quarterly results, shares surge",
            f"Analysts upgrade {symbol} to 'Strong Buy' following market expansion",
            f"{symbol} faces regulatory scrutiny over new policy",
            f"Market volatility impacts {symbol} stock price",
            f"{symbol} announces strategic partnership with global tech leader",
            f"Investors cautious on {symbol} ahead of earnings report",
            f"{symbol} CEO optimistic about future growth prospects"
        ]
        
        # Select first 'limit' templates
        articles = []
        for i in range(min(limit, len(mock_templates))):
            articles.append({
                'title': mock_templates[i],
                'description': f"Brief details about {mock_templates[i]} and its impact on the market.",
                'source': 'Financial Times',
                'url': 'https://example.com/news',
                'published_at': datetime.now().isoformat()
            })
        return articles

_news_fetcher = None

def get_news_fetcher() -> NewsFetcher:
    """Get or create singleton instance"""
    global _news_fetcher
    if _news_fetcher is None:
        _news_fetcher = NewsFetcher()
    return _news_fetcher
