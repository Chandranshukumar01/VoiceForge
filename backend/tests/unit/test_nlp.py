"""
Test NLP Service
"""
import pytest
from app.services.nlp_service import NLPService

import pytest
from unittest.mock import patch, MagicMock
from app.services.nlp_service import NLPService

def test_sentiment_analysis():
    nlp = NLPService()
    
    with patch.object(nlp, '_load_sentiment'):
        nlp._sentiment_pipe = MagicMock()
        nlp._sentiment_pipe.return_value = [{"label": "positive", "score": 0.95}]
        
        # Positive
        res = nlp.analyze_sentiment("I love this amazing product! used it every day.")
        assert res["label"] in ["positive", "happy", "joy", "4 stars", "5 stars"] or res["score"] > 0
        
        nlp._sentiment_pipe.return_value = [{"label": "negative", "score": 0.95}]
        # Negative
        res = nlp.analyze_sentiment("I hate this terrible bug. It is annoying.")
        assert res["label"] in ["negative", "sad", "angry", "1 star", "2 stars"] or res["score"] < 0
        
        nlp._sentiment_pipe.return_value = [{"label": "neutral", "score": 0.95}]
        # Neutral
        res = nlp.analyze_sentiment("The implementation is done in Python.")
        assert -0.2 <= res["score"] <= 1.0

def test_keywords_extraction():
    nlp = NLPService()
    
    with patch.object(nlp, '_load_keywords'):
        nlp._kw_model = MagicMock()
        nlp._kw_model.extract_keywords.return_value = [("artificial intelligence", 0.9), ("machine learning", 0.8)]
        
        text = "Artificial Intelligence and Machine Learning are transforming software engineering with rapid value."
        keywords = nlp.extract_keywords(text)
        assert len(keywords) > 0
    
def test_summarization():
    nlp = NLPService()
    
    with patch.object(nlp, '_load_summary'):
        nlp._summary_pipe = MagicMock()
        nlp._summary_pipe.return_value = [{"summary_text": "Python is a generic programming language."}]
        
        text = "Python is a high-level, general-purpose programming language. Its design philosophy emphasizes code readability with the use of significant indentation. Python is dynamically-typed and garbage-collected. It supports multiple programming paradigms, including structured, object-oriented and functional programming."
        summary = nlp.generate_summary(text, min_length=10, max_length=20)
        assert len(summary) > 0
        assert len(summary) < len(text)
