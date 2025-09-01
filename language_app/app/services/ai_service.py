from openai import AsyncOpenAI
from app.core.config import settings
from app.models.conversation import ConversationContext
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)

class AIService:
    def __init__(self):
        self.openai_client = None
        if settings.OPENAI_API_KEY:
            self.openai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
    
    async def generate_response(
        self, 
        message: str, 
        context: ConversationContext
    ) -> Dict[str, Any]:
        """Generate AI response based on user message and conversation context"""
        if not self.openai_client:
            raise ValueError("OpenAI API key not configured")
        
        try:
            system_prompt = self._build_system_prompt(context)
            
            response = await self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": message}
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            return {
                "content": response.choices[0].message.content,
                "corrections": [],  # TODO: Implement correction detection
                "vocabulary_notes": []  # TODO: Implement vocabulary extraction
            }
            
        except Exception as e:
            logger.error(f"Error generating AI response: {str(e)}")
            raise
    
    def _build_system_prompt(self, context: ConversationContext) -> str:
        """Build system prompt based on conversation context"""
        language_instructions = self._get_language_instructions(
            context.target_language,
            context.formality_preference,
            context.script_preference
        )
        
        return f"""You are a helpful language learning assistant for {context.target_language}.
        
User Context:
- Target Language: {context.target_language}
- Proficiency Level: {context.proficiency_level}
- Learning Focus: {context.learning_focus}
- Formality Preference: {context.formality_preference}
- Script Preference: {context.script_preference}

{language_instructions}

Guidelines:
1. Adapt your responses to the user's proficiency level
2. Focus on their learning goals ({context.learning_focus})
3. Provide helpful corrections when needed
4. Introduce new vocabulary gradually
5. Be encouraging and supportive"""
    
    def _get_language_instructions(
        self, 
        language: str, 
        formality: str, 
        script: str
    ) -> str:
        """Get language-specific instructions"""
        if language == "korean":
            return f"""Korean Language Instructions:
- Use appropriate honorific levels based on formality preference: {formality}
- Include romanization (hangul) when helpful
- Explain cultural context when relevant
- Focus on proper grammar patterns and sentence endings"""
        
        elif language == "chinese":
            return f"""Chinese Language Instructions:
- Use {script} characters as preferred
- Include pinyin romanization when helpful
- Explain tone usage and pronunciation
- Provide cultural context for expressions
- Focus on proper character usage and grammar"""
        
        return "Provide clear, helpful responses in the target language."

ai_service = AIService()