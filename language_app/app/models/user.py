from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from enum import Enum

class Language(str, Enum):
    KOREAN = "korean"
    CHINESE = "chinese"

class ProficiencyLevel(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"

class LearningFocus(str, Enum):
    CONVERSATION = "conversation"
    GRAMMAR = "grammar"
    VOCABULARY = "vocabulary"

class FormalityPreference(str, Enum):
    FORMAL = "formal"
    INFORMAL = "informal"
    MIXED = "mixed"

class ScriptPreference(str, Enum):
    SIMPLIFIED = "simplified"
    TRADITIONAL = "traditional"
    BOTH = "both"

class UserBase(BaseModel):
    email: EmailStr
    username: str
    target_language: Language
    proficiency_level: ProficiencyLevel = ProficiencyLevel.BEGINNER
    learning_focus: LearningFocus = LearningFocus.CONVERSATION
    formality_preference: FormalityPreference = FormalityPreference.MIXED
    script_preference: ScriptPreference = ScriptPreference.SIMPLIFIED

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    username: Optional[str] = None
    target_language: Optional[Language] = None
    proficiency_level: Optional[ProficiencyLevel] = None
    learning_focus: Optional[LearningFocus] = None
    formality_preference: Optional[FormalityPreference] = None
    script_preference: Optional[ScriptPreference] = None

class User(UserBase):
    id: str
    is_active: bool = True
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True