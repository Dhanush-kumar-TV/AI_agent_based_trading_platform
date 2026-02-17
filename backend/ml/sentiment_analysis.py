"""
Sentiment Analysis Module
Uses FinBERT for financial sentiment classification
"""

import logging
from typing import Dict, List, Optional
try:
    from transformers import AutoTokenizer, AutoModelForSequenceClassification
    import torch
    import torch.nn.functional as F
    HAS_TRANSFORMERS = True
except ImportError:
    HAS_TRANSFORMERS = False

logger = logging.getLogger(__name__)

class SentimentAnalyzer:
    """
    Sentiment Analyzer using FinBERT model
    Provides sentiment scores for financial text
    """
    
    def __init__(self, model_name: str = "ProsusAI/finbert"):
        """Initialize sentiment analyzer"""
        global HAS_TRANSFORMERS
        self.model_name = model_name
        self.tokenizer = None
        self.model = None
        self.device = "cuda" if HAS_TRANSFORMERS and torch.cuda.is_available() else "cpu"
        
        if HAS_TRANSFORMERS:
            try:
                logger.info(f"Loading FinBERT model: {self.model_name} on {self.device}")
                self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
                self.model = AutoModelForSequenceClassification.from_pretrained(self.model_name).to(self.device)
                logger.info("FinBERT model loaded successfully")
            except Exception as e:
                logger.error(f"Failed to load FinBERT model: {e}")
                HAS_TRANSFORMERS = False
        else:
            logger.warning("Transformers/Torch not found. Using dummy sentiment analyzer.")

    def analyze_sentiment(self, text: str) -> float:
        """
        Analyze sentiment of a single text string
        
        Args:
            text: Input text
            
        Returns:
            float: Sentiment score (-1.0 to +1.0)
        """
        if not HAS_TRANSFORMERS or not self.model or not self.tokenizer:
            # Simple dummy sentiment based on keywords if model failed to load
            text_lower = text.lower()
            if any(word in text_lower for word in ["profit", "up", "gain", "buy", "bullish", "growth"]):
                return 0.5
            if any(word in text_lower for word in ["loss", "down", "fall", "sell", "bearish", "decline"]):
                return -0.5
            return 0.0

        try:
            inputs = self.tokenizer(text, return_tensors="pt", truncation=True, max_length=512).to(self.device)
            outputs = self.model(**inputs)
            probs = F.softmax(outputs.logits, dim=-1)
            
            # FinBERT classes: [positive, negative, neutral]
            # Map to -1.0 to +1.0 scale
            # score = prob(pos) - prob(neg)
            pos_prob = probs[0][0].item()
            neg_prob = probs[0][1].item()
            
            score = pos_prob - neg_prob
            return score
            
        except Exception as e:
            logger.error(f"Sentiment analysis failed: {e}")
            return 0.0

    def analyze_batch(self, texts: List[str]) -> List[float]:
        """Analyze batch of texts"""
        return [self.analyze_sentiment(t) for t in texts]

_analyzer = None

def get_sentiment_analyzer() -> SentimentAnalyzer:
    """Get or create singleton instance"""
    global _analyzer
    if _analyzer is None:
        _analyzer = SentimentAnalyzer()
    return _analyzer
