from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from enum import Enum

class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"

class Correction(BaseModel):
    original: str
    corrected: str
    explanation: str
    severity: str  # "minor", "major", "critical"

class VocabularyNote(BaseModel):
    word: str
    definition: str
    pronunciation: Optional[str] = None
    example_sentence: Optional[str] = None
    difficulty_level: str = "intermediate"

class ChatMessageBase(BaseModel):
    content: str
    role: MessageRole
    language: str
    audio_url: Optional[str] = None
    corrections: List[Correction] = []
    vocabulary_notes: List[VocabularyNote] = []

class ChatMessageCreate(ChatMessageBase):
    session_id: str

class ChatMessage(ChatMessageBase):
    id: str
    session_id: str
    timestamp: datetime
    
    class Config:
        from_attributes = True

class ConversationContext(BaseModel):
    user_id: str
    target_language: str
    proficiency_level: str
    learning_focus: str
    formality_preference: str
    script_preference: str

class ChatSessionBase(BaseModel):
    user_id: str
    topic: Optional[str] = None
    difficulty_level: str = "intermediate"

class ChatSessionCreate(ChatSessionBase):
    pass

class ChatSession(ChatSessionBase):
    id: str
    created_at: datetime
    updated_at: datetime
    is_active: bool = True
    message_count: int = 0
    
    class Config:
        from_attributes = True