"""
Translation Service
Handles text and audio translation using Helsinki-NLP MarianMT models
Lightweight local translation without requiring large model downloads
"""

import logging
from typing import Optional, List, Dict, Any, Tuple
from functools import lru_cache

logger = logging.getLogger(__name__)

# Supported language pairs (source -> target)
# Using Helsinki-NLP MarianMT models which are ~300MB each
SUPPORTED_PAIRS = {
    # To English
    "hi-en": "Helsinki-NLP/opus-mt-hi-en",  # Hindi to English
    "es-en": "Helsinki-NLP/opus-mt-es-en",  # Spanish to English
    "fr-en": "Helsinki-NLP/opus-mt-fr-en",  # French to English
    "de-en": "Helsinki-NLP/opus-mt-de-en",  # German to English
    "zh-en": "Helsinki-NLP/opus-mt-zh-en",  # Chinese to English
    "ja-en": "Helsinki-NLP/opus-mt-ja-en",  # Japanese to English
    "ko-en": "Helsinki-NLP/opus-mt-ko-en",  # Korean to English
    "ar-en": "Helsinki-NLP/opus-mt-ar-en",  # Arabic to English
    "ru-en": "Helsinki-NLP/opus-mt-ru-en",  # Russian to English
    "pt-en": "Helsinki-NLP/opus-mt-pt-en",  # Portuguese to English
    
    # From English
    "en-hi": "Helsinki-NLP/opus-mt-en-hi",  # English to Hindi
    "en-es": "Helsinki-NLP/opus-mt-en-es",  # English to Spanish
    "en-fr": "Helsinki-NLP/opus-mt-en-fr",  # English to French
    "en-de": "Helsinki-NLP/opus-mt-en-de",  # English to German
    "en-zh": "Helsinki-NLP/opus-mt-en-zh",  # English to Chinese
    "en-ja": "Helsinki-NLP/opus-mt-en-jap", # English to Japanese
    "en-ko": "Helsinki-NLP/opus-mt-en-ko",  # English to Korean
    "en-ar": "Helsinki-NLP/opus-mt-en-ar",  # English to Arabic
    "en-ru": "Helsinki-NLP/opus-mt-en-ru",  # English to Russian
}

# Language metadata for UI
LANGUAGE_INFO = {
    "en": {"name": "English", "flag": "🇺🇸", "native": "English", "default_voice": "af_bella"},
    "hi": {"name": "Hindi", "flag": "🇮🇳", "native": "हिन्दी", "default_voice": "hi-IN-SwaraNeural"},
    "es": {"name": "Spanish", "flag": "🇪🇸", "native": "Español", "default_voice": "es-ES-ElviraNeural"},
    "fr": {"name": "French", "flag": "🇫🇷", "native": "Français", "default_voice": "fr-FR-DeniseNeural"},
    "de": {"name": "German", "flag": "🇩🇪", "native": "Deutsch", "default_voice": "de-DE-KatjaNeural"},
    "zh": {"name": "Chinese", "flag": "🇨🇳", "native": "中文", "default_voice": "zh-CN-XiaoxiaoNeural"},
    "ja": {"name": "Japanese", "flag": "🇯🇵", "native": "日本語", "default_voice": "ja-JP-NanamiNeural"},
    "ko": {"name": "Korean", "flag": "🇰🇷", "native": "한국어", "default_voice": "ko-KR-SunHiNeural"},
    "ar": {"name": "Arabic", "flag": "🇸🇦", "native": "العربية", "default_voice": "ar-SA-ZariyahNeural"},
    "ru": {"name": "Russian", "flag": "🇷🇺", "native": "Русский", "default_voice": "ru-RU-SvetlanaNeural"},
    "pt": {"name": "Portuguese", "flag": "🇧🇷", "native": "Português", "default_voice": "pt-BR-FranciscaNeural"},
}

# Cache for loaded models
_translation_models: Dict[str, Any] = {}


def get_translation_model(pair: str):
    """
    Lazy-load a translation model for a specific language pair.
    
    Args:
        pair: Language pair code (e.g., "hi-en", "en-es")
    
    Returns:
        Tuple of (tokenizer, model)
    """
    global _translation_models
    
    if pair not in _translation_models:
        if pair not in SUPPORTED_PAIRS:
            raise ValueError(f"Unsupported language pair: {pair}. Supported: {list(SUPPORTED_PAIRS.keys())}")
        
        try:
            from transformers import MarianMTModel, MarianTokenizer
            
            model_name = SUPPORTED_PAIRS[pair]
            logger.info(f"Loading translation model: {model_name}")
            
            tokenizer = MarianTokenizer.from_pretrained(model_name)
            model = MarianMTModel.from_pretrained(model_name)
            
            _translation_models[pair] = (tokenizer, model)
            logger.info(f"✅ Loaded translation model for {pair}")
            
        except Exception as e:
            logger.error(f"Failed to load translation model for {pair}: {e}")
            raise
    
    return _translation_models[pair]


class TranslationService:
    """
    Translation service using Helsinki-NLP MarianMT models.
    Supports text translation with optional STT/TTS integration.
    """
    
    def __init__(self):
        """Initialize the translation service."""
        self._preloaded_pairs: List[str] = []
    
    def get_supported_languages(self) -> List[Dict[str, Any]]:
        """Get list of supported languages with metadata."""
        return [
            {"code": code, **info}
            for code, info in LANGUAGE_INFO.items()
        ]
    
    def get_supported_pairs(self) -> List[Dict[str, str]]:
        """Get list of supported translation pairs."""
        pairs = []
        for pair_code in SUPPORTED_PAIRS.keys():
            src, tgt = pair_code.split("-")
            pairs.append({
                "code": pair_code,
                "source": LANGUAGE_INFO.get(src, {"name": src}),
                "target": LANGUAGE_INFO.get(tgt, {"name": tgt}),
            })
        return pairs
    
    def translate_text(
        self,
        text: str,
        source_lang: str,
        target_lang: str,
        max_length: int = 512,
    ) -> Dict[str, Any]:
        """
        Translate text from source to target language.
        
        Args:
            text: Text to translate
            source_lang: Source language code (e.g., "hi", "en")
            target_lang: Target language code (e.g., "en", "es")
            max_length: Maximum output length
        
        Returns:
            Dict with translated text and metadata
        """
        import time
        start_time = time.time()
        
        # Normalize language codes
        src = source_lang.split("-")[0].lower()
        tgt = target_lang.split("-")[0].lower()
        pair = f"{src}-{tgt}"
        
        if pair not in SUPPORTED_PAIRS:
            # Try reverse lookup or pivot through English
            if src == tgt:
                return {
                    "translated_text": text,
                    "source_lang": src,
                    "target_lang": tgt,
                    "processing_time": 0,
                    "note": "Same language, no translation needed"
                }
            raise ValueError(f"Unsupported pair: {pair}. Use pivot translation through English.")
        
        try:
            tokenizer, model = get_translation_model(pair)
            
            # Tokenize and translate
            inputs = tokenizer(text, return_tensors="pt", padding=True, truncation=True, max_length=max_length)
            translated = model.generate(**inputs, max_length=max_length)
            translated_text = tokenizer.decode(translated[0], skip_special_tokens=True)
            
            processing_time = time.time() - start_time
            
            return {
                "translated_text": translated_text,
                "source_lang": src,
                "target_lang": tgt,
                "source_text": text,
                "processing_time": round(processing_time, 3),
                "model_used": SUPPORTED_PAIRS[pair],
                "word_count": len(translated_text.split()),
            }
            
        except Exception as e:
            logger.error(f"Translation failed: {e}")
            raise
    
    def translate_with_pivot(
        self,
        text: str,
        source_lang: str,
        target_lang: str,
    ) -> Dict[str, Any]:
        """
        Translate text using English as pivot language.
        Useful for pairs not directly supported (e.g., hi -> es).
        
        Args:
            text: Text to translate
            source_lang: Source language code
            target_lang: Target language code
        
        Returns:
            Dict with translated text and metadata
        """
        import time
        start_time = time.time()
        
        src = source_lang.split("-")[0].lower()
        tgt = target_lang.split("-")[0].lower()
        
        # Direct pair check
        direct_pair = f"{src}-{tgt}"
        if direct_pair in SUPPORTED_PAIRS:
            return self.translate_text(text, src, tgt)
        
        # Pivot through English
        if src == "en":
            return self.translate_text(text, "en", tgt)
        elif tgt == "en":
            return self.translate_text(text, src, "en")
        else:
            # src -> en -> tgt
            step1 = self.translate_text(text, src, "en")
            intermediate_text = step1["translated_text"]
            
            step2 = self.translate_text(intermediate_text, "en", tgt)
            
            processing_time = time.time() - start_time
            
            return {
                "translated_text": step2["translated_text"],
                "source_lang": src,
                "target_lang": tgt,
                "source_text": text,
                "intermediate_text": intermediate_text,
                "processing_time": round(processing_time, 3),
                "pivot_used": True,
                "word_count": len(step2["translated_text"].split()),
            }
    
    def detect_language(self, text: str) -> Dict[str, Any]:
        """
        Detect the language of input text.
        Uses langdetect library for fast detection.
        
        Args:
            text: Text to analyze
        
        Returns:
            Dict with detected language and confidence
        """
        try:
            from langdetect import detect, detect_langs
            
            detected = detect(text)
            probabilities = detect_langs(text)
            
            return {
                "detected_language": detected,
                "language_info": LANGUAGE_INFO.get(detected, {"name": detected}),
                "confidence": probabilities[0].prob if probabilities else 0.0,
                "all_probabilities": [
                    {"lang": p.lang, "prob": round(p.prob, 3)}
                    for p in probabilities[:3]
                ]
            }
        except Exception as e:
            logger.warning(f"Language detection failed: {e}")
            return {
                "detected_language": "unknown",
                "confidence": 0.0,
                "error": str(e)
            }
    
    def preload_models(self, pairs: List[str]) -> None:
        """
        Preload translation models for faster first-request performance.
        
        Args:
            pairs: List of language pairs to preload (e.g., ["hi-en", "en-hi"])
        """
        for pair in pairs:
            if pair in SUPPORTED_PAIRS:
                try:
                    get_translation_model(pair)
                    self._preloaded_pairs.append(pair)
                except Exception as e:
                    logger.warning(f"Failed to preload {pair}: {e}")
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about loaded models."""
        return {
            "loaded_models": list(_translation_models.keys()),
            "supported_pairs": list(SUPPORTED_PAIRS.keys()),
            "preloaded_pairs": self._preloaded_pairs,
            "total_supported": len(SUPPORTED_PAIRS),
        }


# Singleton instance
_translation_service: Optional[TranslationService] = None


def get_translation_service() -> TranslationService:
    """Get or create the TranslationService singleton."""
    global _translation_service
    if _translation_service is None:
        _translation_service = TranslationService()
    return _translation_service
