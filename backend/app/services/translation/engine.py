"""
Translation engine implementation.
"""

import logging
from typing import Optional
import asyncio

from .models import TranslationRequest, TranslationResult

logger = logging.getLogger(__name__)


class TranslationEngine:
    """Core translation engine using argostranslate for offline, fast translations"""
    
    def __init__(self):
        self.models = {}
        self.supported_pairs = set()
        self._index_updated = False
    
    def _ensure_index_updated(self):
        """Update package index once per session"""
        if not self._index_updated:
            import argostranslate.package
            logger.info("Updating Argos Translate package index...")
            argostranslate.package.update_package_index()
            self._index_updated = True

    def load_model(self, source_lang: str, target_lang: str):
        """Load translation model for language pair, downloading if necessary"""
        import argostranslate.package
        import argostranslate.translate
        
        pair = f"{source_lang}-{target_lang}"
        
        if pair not in self.models:
            # Check if already installed
            installed_languages = argostranslate.translate.get_installed_languages()
            source_lang_obj = next((lang for lang in installed_languages if lang.code == source_lang), None)
            target_lang_obj = next((lang for lang in installed_languages if lang.code == target_lang), None)
            
            translation_model = None
            if source_lang_obj and target_lang_obj:
                translation_model = source_lang_obj.get_translation(target_lang_obj)
                
            if translation_model is None:
                logger.info(f"Model for {pair} not found locally. Attempting to download...")
                self._ensure_index_updated()
                
                available_packages = argostranslate.package.get_available_packages()
                package_to_install = next(
                    filter(
                        lambda x: x.from_code == source_lang and x.to_code == target_lang, available_packages
                    ),
                    None
                )
                
                if package_to_install is None:
                    raise ValueError(f"Translation from {source_lang} to {target_lang} is not supported.")
                
                logger.info(f"Downloading package: {package_to_install}")
                argostranslate.package.install_from_path(package_to_install.download())
                
                # Reload to get the newly installed model
                installed_languages = argostranslate.translate.get_installed_languages()
                source_lang_obj = next(lang for lang in installed_languages if lang.code == source_lang)
                target_lang_obj = next(lang for lang in installed_languages if lang.code == target_lang)
                translation_model = source_lang_obj.get_translation(target_lang_obj)
            
            logger.info(f"✅ Loaded translation model: {pair}")
            self.models[pair] = translation_model
            self.supported_pairs.add(pair)
            
        return self.models.get(pair)
    
    async def translate(self, request: TranslationRequest) -> TranslationResult:
        """Translate text using Argos Translate"""
        try:
            # 1. Load the model synchronously first to ensure it's loaded 
            # (the load_model method itself has some blocking file IO)
            model = await asyncio.to_thread(self.load_model, request.source_lang, request.target_lang)
            
            if not model:
                raise ValueError(f"Failed to load translation model for {request.source_lang}->{request.target_lang}")
                
            # 2. Perform translation in a separate thread so it doesn't block the async event loop
            translated = await asyncio.to_thread(model.translate, request.text)
            
            return TranslationResult(
                translated_text=translated,
                source_lang=request.source_lang,
                target_lang=request.target_lang,
                confidence=0.95,  # Argos doesn't provide granular confidence, assuming high if successful
            )
        except Exception as e:
            logger.error(f"Translation failed: {e}")
            raise e
