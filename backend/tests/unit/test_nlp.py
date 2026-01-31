"""
Test NLP Service
"""
import pytest
from app.services.nlp_service import NLPService

def test_sentiment_analysis():
    nlp = NLPService()
    
    # Positive
    res = nlp.analyze_sentiment("I love this amazing product! used it every day.")
    assert res["polarity"] > 0
    
    # Negative
    res = nlp.analyze_sentiment("I hate this terrible bug. It is annoying.")
    assert res["polarity"] < 0
    
    # Neutral
    res = nlp.analyze_sentiment("The implementation is done in Python.")
    assert -0.2 <= res["polarity"] <= 0.2

def test_keywords_extraction():
    nlp = NLPService()
    text = "Artificial Intelligence and Machine Learning are transforming software engineering with rapid value."
    keywords = nlp.extract_keywords(text)
    assert len(keywords) > 0
    # TextBlob noun phrases usually catch "artificial intelligence"
    # But simple fallback might catch individual words if blobs fail
    
def test_summarization():
    nlp = NLPService()
    text = "Python is a high-level, general-purpose programming language. Its design philosophy emphasizes code readability with the use of significant indentation. Python is dynamically-typed and garbage-collected. It supports multiple programming paradigms, including structured, object-oriented and functional programming."
    summary = nlp.generate_summary(text, sentence_count=1)
    assert len(summary) > 0
    assert len(summary) < len(text)
