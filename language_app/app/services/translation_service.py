from google.cloud import translate_v2 as translate
from app.core.config import settings
from typing import Optional, Dict, Any, List
import logging

logger = logging.getLogger(__name__)

class TranslationService:
    def __init__(self):
        self.translate_client = None
        if settings.GOOGLE_TRANSLATE_KEY:
            # Note: In production, you'd use service account credentials
            # For now, we'll use API key authentication
            self.translate_client = translate.Client(
                api_key=settings.GOOGLE_TRANSLATE_KEY
            )
    
    async def translate_text(
        self, 
        text: str, 
        target_language: str, 
        source_language: str = "auto"
    ) -> Dict[str, Any]:
        """Translate text to target language"""
        if not self.translate_client:
            raise ValueError("Google Translate API key not configured")
        
        try:
            # Language code mapping
            language_map = {
                "korean": "ko",
                "chinese": "zh",
                "english": "en"
            }
            
            target_lang_code = language_map.get(target_language, target_language)
            source_lang_code = language_map.get(source_language, source_language) if source_language != "auto" else "auto"
            
            # Perform translation
            result = self.translate_client.translate(
                text,
                target_language=target_lang_code,
                source_language=source_lang_code if source_lang_code != "auto" else None
            )
            
            return {
                "translated_text": result['translatedText'],
                "detected_source_language": result.get('detectedSourceLanguage', source_language),
                "confidence": 1.0  # Google Translate v2 doesn't provide confidence scores
            }
            
        except Exception as e:
            logger.error(f"Translation error: {str(e)}")
            raise
    
    async def detect_language(self, text: str) -> Dict[str, Any]:
        """Detect the language of the given text"""
        if not self.translate_client:
            raise ValueError("Google Translate API key not configured")
        
        try:
            result = self.translate_client.detect_language(text)
            
            return {
                "language": result['language'],
                "confidence": result['confidence']
            }
            
        except Exception as e:
            logger.error(f"Language detection error: {str(e)}")
            raise
    
    async def get_supported_languages(self) -> List[Dict[str, str]]:
        """Get list of supported languages"""
        if not self.translate_client:
            raise ValueError("Google Translate API key not configured")
        
        try:
            languages = self.translate_client.get_languages()
            return [
                {
                    "code": lang['language'],
                    "name": lang.get('name', lang['language'])
                }
                for lang in languages
            ]
            
        except Exception as e:
            logger.error(f"Error getting supported languages: {str(e)}")
            raise

translation_service = TranslationService()