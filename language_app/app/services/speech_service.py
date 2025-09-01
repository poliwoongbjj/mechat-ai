import azure.cognitiveservices.speech as speechsdk
from app.core.config import settings
from typing import Optional, Dict, Any
import logging
import tempfile
import os

logger = logging.getLogger(__name__)

class SpeechService:
    def __init__(self):
        self.speech_config = None
        if settings.AZURE_SPEECH_KEY and settings.AZURE_SPEECH_REGION:
            self.speech_config = speechsdk.SpeechConfig(
                subscription=settings.AZURE_SPEECH_KEY,
                region=settings.AZURE_SPEECH_REGION
            )
    
    async def speech_to_text(
        self, 
        audio_data: bytes, 
        language: str = "ko-KR"
    ) -> Dict[str, Any]:
        """Convert speech audio to text"""
        if not self.speech_config:
            raise ValueError("Azure Speech service not configured")
        
        try:
            # Save audio data to temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_file:
                temp_file.write(audio_data)
                temp_file_path = temp_file.name
            
            # Configure speech recognizer
            audio_config = speechsdk.audio.AudioConfig(filename=temp_file_path)
            
            # Set language based on target language
            language_map = {
                "korean": "ko-KR",
                "chinese": "zh-CN"
            }
            recognition_language = language_map.get(language, "ko-KR")
            self.speech_config.speech_recognition_language = recognition_language
            
            speech_recognizer = speechsdk.SpeechRecognizer(
                speech_config=self.speech_config,
                audio_config=audio_config
            )
            
            # Perform recognition
            result = speech_recognizer.recognize_once()
            
            # Clean up temporary file
            os.unlink(temp_file_path)
            
            if result.reason == speechsdk.ResultReason.RecognizedSpeech:
                return {
                    "text": result.text,
                    "confidence": 1.0,  # Azure doesn't provide confidence in basic tier
                    "language": recognition_language
                }
            else:
                return {
                    "text": "",
                    "error": "Speech recognition failed",
                    "reason": str(result.reason)
                }
                
        except Exception as e:
            logger.error(f"Speech-to-text error: {str(e)}")
            if 'temp_file_path' in locals():
                try:
                    os.unlink(temp_file_path)
                except:
                    pass
            raise
    
    async def text_to_speech(
        self, 
        text: str, 
        language: str = "korean",
        voice_name: Optional[str] = None
    ) -> bytes:
        """Convert text to speech audio"""
        if not self.speech_config:
            raise ValueError("Azure Speech service not configured")
        
        try:
            # Voice mapping for different languages
            voice_map = {
                "korean": voice_name or "ko-KR-SunHiNeural",
                "chinese": voice_name or "zh-CN-XiaoxiaoNeural"
            }
            
            selected_voice = voice_map.get(language, "ko-KR-SunHiNeural")
            self.speech_config.speech_synthesis_voice_name = selected_voice
            
            # Create synthesizer
            synthesizer = speechsdk.SpeechSynthesizer(
                speech_config=self.speech_config,
                audio_config=None
            )
            
            # Synthesize speech
            result = synthesizer.speak_text(text)
            
            if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
                return result.audio_data
            else:
                raise Exception(f"Speech synthesis failed: {result.reason}")
                
        except Exception as e:
            logger.error(f"Text-to-speech error: {str(e)}")
            raise
    
    async def check_pronunciation(
        self, 
        audio_data: bytes, 
        reference_text: str, 
        language: str = "korean"
    ) -> Dict[str, Any]:
        """Check pronunciation accuracy against reference text"""
        # TODO: Implement pronunciation assessment using Azure Speech
        # This requires Azure Speech Service Pronunciation Assessment
        return {
            "accuracy_score": 0.0,
            "fluency_score": 0.0,
            "completeness_score": 0.0,
            "pronunciation_score": 0.0,
            "error": "Pronunciation assessment not implemented yet"
        }

speech_service = SpeechService()