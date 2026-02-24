"""
NLP Service
Handles text analysis, sentiment, keywords, and summarization
"""

import logging
from typing import List, Dict, Any, Optional
import nltk
from textblob import TextBlob
from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.lsa import LsaSummarizer
from sumy.nlp.stemmers import Stemmer
from sumy.utils import get_stop_words
from collections import Counter
import re

logger = logging.getLogger(__name__)


class NLPService:
    """
    Service for Natural Language Processing tasks
    Uses local libraries (TextBlob, Sumy) to avoid API costs
    """
    
    def __init__(self):
        self._ensure_nltk_resources()
    
    def _ensure_nltk_resources(self):
        """Download necessary NLTK data if missing"""
        resources = ["punkt", "averaged_perceptron_tagger", "brown"]
        for resource in resources:
            try:
                nltk.data.find(f"tokenizers/{resource}")
            except LookupError:
                try:
                    nltk.data.find(f"corpora/{resource}")
                except LookupError:
                    try:
                        nltk.data.find(f"taggers/{resource}")
                    except LookupError:
                        logger.info(f"Downloading NLTK resource: {resource}")
                        nltk.download(resource, quiet=True)
        # sumy specific
        try:
            nltk.data.find("tokenizers/punkt_tab")
        except LookupError:
            nltk.download("punkt", quiet=True)
            nltk.download("punkt_tab", quiet=True)

    def analyze_sentiment(self, text: str) -> Dict[str, float]:
        """
        Analyze sentiment of text
        Returns: {polarity: -1.0 to 1.0, subjectivity: 0.0 to 1.0}
        """
        if not text:
            return {"polarity": 0.0, "subjectivity": 0.0}
            
        blob = TextBlob(text)
        return {
            "polarity": round(blob.sentiment.polarity, 2),
            "subjectivity": round(blob.sentiment.subjectivity, 2)
        }
    
    def extract_keywords(self, text: str, max_keywords: int = 10) -> List[Dict[str, Any]]:
        """
        Extract keywords/keyphrases from text
        Returns list of {"text": str, "count": int}
        """
        if not text:
            return []
            
        blob = TextBlob(text)
        
        # Get noun phrases
        noun_phrases = blob.noun_phrases
        
        if noun_phrases:
            # Count frequency
            counts = Counter(noun_phrases)
            # Return top N
            return [{"text": phrase, "count": count} for phrase, count in counts.most_common(max_keywords)]
        
        # Fallback to simple word frequency if no noun phrases
        stop_words = set(["the", "a", "an", "in", "on", "at", "to", "for", "of", "and", "or", "is", "are", "was", "were", "it", "that", "this"])
        words = [w.lower() for w in re.findall(r'\w+', text) if len(w) > 3 and w.lower() not in stop_words]
        counts = Counter(words)
        return [{"text": word, "count": count} for word, count in counts.most_common(max_keywords)]

    def extract_action_items(self, text: str) -> List[str]:
        """
        Extract potential action items using regex patterns.
        Looks for phrases like "I will", "we need to", "todo", etc.
        """
        if not text:
            return []
            
        action_patterns = [
            r"(?i)(?:I|we|you|he|she|they) (?:will|shall|must|should|need to|have to|going to) (.*?)[\.,]",
            r"(?i)(?:let's|lets) (.*?)[\.,]",
            r"(?i)(?:action item|todo|to-do)[:\s](.*?)[\.,]",
            r"(?i)(?:please|plz) (.*?)[\.,]",
            r"(?i)(?:make sure|ensure) (?:to|that)? (.*?)[\.,]",
            r"(?i)(?:don't forget|remember) to (.*?)[\.,]",
        ]
        
        action_items = []
        
        # Split into sentences first for better context
        sentences = nltk.sent_tokenize(text)
        
        for sentence in sentences:
            for pattern in action_patterns:
                matches = re.findall(pattern, sentence)
                for match in matches:
                    # Clean up the match
                    item = match.strip()
                    if len(item) > 5: # Filter out short noise
                        # Try to capture full sentence context if match is short
                        if len(item.split()) < 3:
                            action_items.append(sentence.strip())
                        else:
                            # Reconstruct "I will [match]" context if reasonable
                            if pattern.startswith(r"(?i)(?:I|we"):
                                # Find usage of the trigger word
                                trigger = re.search(r"(will|shall|must|should|need to|have to|going to)", sentence, re.IGNORECASE)
                                if trigger:
                                    start = trigger.start()
                                    action_items.append(sentence[start:].strip())
                                else:
                                    action_items.append(item)
                            else:
                                action_items.append(item)
                        break # One action item per sentence is usually enough
        
        return list(set(action_items)) # Dedup

    def generate_summary(self, text: str, sentence_count: int = 3) -> str:
        """
        Generate extractive summary using LSA
        """
        if not text:
            return ""
            
        try:
            language = "english" # Default to english for now
            parser = PlaintextParser.from_string(text, Tokenizer(language))
            stemmer = Stemmer(language)
            summarizer = LsaSummarizer(stemmer)
            summarizer.stop_words = get_stop_words(language)
            
            summary_sentences = summarizer(parser.document, sentence_count)
            return " ".join([str(s) for s in summary_sentences])
        except Exception as e:
            logger.warning(f"Summarization failed: {e}")
            # Fallback: simple first N sentences
            sentences = text.split('.')
            return ".".join(sentences[:sentence_count]) + "."

    def analyze_transcript(self, text: str) -> Dict[str, Any]:
        """
        Run full NLP pipeline on transcript text
        """
        return {
            "sentiment": self.analyze_sentiment(text),
            "keywords": self.extract_keywords(text),
            "summary": self.generate_summary(text),
            "action_items": self.extract_action_items(text),
        }


# Singleton instance
_nlp_service = None

def get_nlp_service() -> NLPService:
    global _nlp_service
    if _nlp_service is None:
        _nlp_service = NLPService()
    return _nlp_service
