import logging
import torch
from typing import List, Dict, Any, Optional
import nltk
from collections import Counter
import re
import time

logger = logging.getLogger(__name__)

class NLPService:
    """
    SOTA NLP Service
    Upgraded from TextBlob/Sumy to RoBERTa, KeyBERT, and BART
    """
    
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self._sentiment_pipe = None
        self._kw_model = None
        self._summary_pipe = None
        self._ensure_nltk_resources()
        logger.info(f"🧠 NLP Service initialized on {self.device}")
    
    def _ensure_nltk_resources(self):
        """Download necessary NLTK data if missing"""
        resources = ["punkt", "averaged_perceptron_tagger", "brown", "punkt_tab", "stopwords"]
        for resource in resources:
            try:
                if resource == "punkt_tab":
                    nltk.data.find("tokenizers/punkt_tab")
                else:
                    nltk.data.find(f"tokenizers/{resource}")
            except LookupError:
                try:
                    logger.info(f"Downloading NLTK resource: {resource}")
                    nltk.download(resource, quiet=True)
                except Exception as e:
                    logger.warning(f"Failed to download NLTK {resource}: {e}")

    def _load_sentiment(self):
        if self._sentiment_pipe is None:
            try:
                from transformers import pipeline
                # cardiffnlp/twitter-roberta-base-sentiment-latest is a SOTA 3-class sentiment model
                self._sentiment_pipe = pipeline(
                    "sentiment-analysis",
                    model="cardiffnlp/twitter-roberta-base-sentiment-latest",
                    device=0 if self.device == "cuda" else -1
                )
                logger.info("✅ NLP Sentiment (RoBERTa) loaded")
            except Exception as e:
                logger.error(f"Failed to load RoBERTa sentiment: {e}")
                self._sentiment_pipe = False

    def _load_keywords(self):
        if self._kw_model is None:
            try:
                from keybert import KeyBERT
                # Uses sentence-transformers internally
                self._kw_model = KeyBERT()
                logger.info("✅ KeyBERT loaded")
            except Exception as e:
                logger.error(f"Failed to load KeyBERT: {e}")
                self._kw_model = False

    def _load_summary(self):
        if self._summary_pipe is None:
            try:
                from transformers import pipeline
                # BART is SOTA for abstractive summarization
                self._summary_pipe = pipeline(
                    "summarization",
                    model="facebook/bart-large-cnn",
                    device=0 if self.device == "cuda" else -1
                )
                logger.info("✅ BART Summarizer loaded")
            except Exception as e:
                logger.error(f"Failed to load BART summarizer: {e}")
                self._summary_pipe = False

    def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """Analyze sentiment using RoBERTa"""
        if not text:
            return {"label": "neutral", "score": 0.0}
            
        self._load_sentiment()
        if not self._sentiment_pipe:
            return {"label": "unknown", "score": 0.0, "error": "Model not loaded"}
            
        try:
            # RoBERTa returns labels like 'positive', 'neutral', 'negative'
            result = self._sentiment_pipe(text[:512])[0]
            # Map score to polarity-like value (-1 to 1) for backward compat if needed
            # but returning raw label/score is better for vertical depth
            return {
                "label": result["label"],
                "score": round(result["score"], 4),
                "version": "roberta-v1"
            }
        except Exception as e:
            logger.error(f"Sentiment analysis failed: {e}")
            return {"label": "error", "score": 0.0}
    
    def extract_keywords(self, text: str, max_keywords: int = 10) -> List[Dict[str, Any]]:
        """Extract keywords using KeyBERT (SOTA)"""
        if not text:
            return []
            
        self._load_keywords()
        if not self._kw_model:
            # Fallback to simple frequency
            return self._fallback_keywords(text, max_keywords)
            
        try:
            # Use KeyBERT for better multi-word embeddings
            keywords = self._kw_model.extract_keywords(
                text, 
                keyphrase_ngram_range=(1, 2), 
                stop_words='english',
                use_mmr=True, 
                diversity=0.7,
                top_n=max_keywords
            )
            return [{"text": kw[0], "score": round(float(kw[1]), 4)} for kw in keywords]
        except Exception as e:
            logger.error(f"KeyBERT extraction failed: {e}")
            return self._fallback_keywords(text, max_keywords)

    def _fallback_keywords(self, text: str, max_keywords: int) -> List[Dict[str, Any]]:
        stop_words = set(["the", "a", "an", "in", "on", "at", "to", "for", "of", "and", "or", "is", "are", "was", "were", "it", "that", "this"])
        words = [w.lower() for w in re.findall(r'\w+', text) if len(w) > 3 and w.lower() not in stop_words]
        counts = Counter(words)
        return [{"text": word, "score": count} for word, count in counts.most_common(max_keywords)]

    def extract_action_items(self, text: str) -> List[str]:
        """Enhanced action item extraction with patterns"""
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
        sentences = nltk.sent_tokenize(text)
        
        for sentence in sentences:
            for pattern in action_patterns:
                matches = re.findall(pattern, sentence)
                for match in matches:
                    item = match.strip()
                    if len(item) > 5:
                        action_items.append(item)
                        break 
        
        return list(set(action_items))

    def segment_topics(self, text: str) -> List[Dict[str, Any]]:
        """Divide long transcript into thematic segments using TextTiling"""
        if not text or len(text) < 500:
            return [{"text": text, "label": "Main Topic"}]
            
        try:
            from nltk.tokenize.texttiling import TextTilingTokenizer
            # TextTiling requires paragraphs separated by double newlines or similar
            # If transcript is one big block, we simulate paragraphs every ~5 sentences
            processed_text = text
            if "\n\n" not in text:
                sentences = nltk.sent_tokenize(text)
                paragraphs = [" ".join(sentences[i:i+5]) for i in range(0, len(sentences), 5)]
                processed_text = "\n\n".join(paragraphs)
            
            tt = TextTilingTokenizer()
            sections = tt.tokenize(processed_text)
            
            segmented = []
            for i, section in enumerate(sections):
                # Clean up the simulated newlines
                clean_section = section.replace("\n\n", " ").strip()
                # Get a mini-label/summary for this segment
                shorter_text = clean_section[:1000]
                keywords = self.extract_keywords(shorter_text, max_keywords=3)
                label = ", ".join([kw["text"] for kw in keywords]) if keywords else f"Section {i+1}"
                
                segmented.append({
                    "id": i,
                    "label": label.title(),
                    "text": clean_section,
                    "char_length": len(clean_section)
                })
            return segmented
        except Exception as e:
            logger.error(f"Topic segmentation failed: {e}")
            return [{"text": text, "label": "General"}]

    def generate_summary(self, text: str, min_length: int = 30, max_length: int = 130) -> str:
        """Generate abstractive summary using BART (SOTA)"""
        if not text or len(text) < 50:
            return text
            
        self._load_summary()
        if not self._summary_pipe:
            return text[:200] + "..."
            
        try:
            # BART abstractive summarization
            summary = self._summary_pipe(
                text[:1024], # BART limit
                max_length=max_length, 
                min_length=min_length, 
                do_sample=False
            )
            return summary[0]['summary_text']
        except Exception as e:
            logger.error(f"BART summarization failed: {e}")
            return text[:200] + "..."

    def analyze_transcript(self, text: str) -> Dict[str, Any]:
        """Full SOTA NLP pipeline"""
        return {
            "sentiment": self.analyze_sentiment(text),
            "keywords": self.extract_keywords(text),
            "summary": self.generate_summary(text),
            "action_items": self.extract_action_items(text),
            "topics": self.segment_topics(text),
            "processed_at": time.time()
        }

_nlp_service = None

def get_nlp_service() -> NLPService:
    global _nlp_service
    if _nlp_service is None:
        _nlp_service = NLPService()
    return _nlp_service
