from pydantic import BaseModel
from typing import Dict, List, Optional
from datetime import datetime

class ProgressStats(BaseModel):
    user_id: str
    total_conversations: int = 0
    total_messages: int = 0
    vocabulary_learned: int = 0
    grammar_corrections: int = 0
    pronunciation_score: Optional[float] = None
    streak_days: int = 0
    last_activity: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class VocabularyItem(BaseModel):
    word: str
    definition: str
    pronunciation: Optional[str] = None
    mastery_level: float = 0.0  # 0.0 to 1.0
    first_encountered: datetime
    last_reviewed: Optional[datetime] = None
    review_count: int = 0
    
    class Config:
        from_attributes = True

class LearningObjective(BaseModel):
    id: str
    user_id: str
    target_language: str
    objective_type: str  # "vocabulary", "grammar", "pronunciation"
    description: str
    target_value: int
    current_value: int = 0
    deadline: Optional[datetime] = None
    is_completed: bool = False
    created_at: datetime

class DailyProgress(BaseModel):
    user_id: str
    date: datetime
    messages_sent: int = 0
    time_spent_minutes: int = 0
    new_vocabulary: int = 0
    corrections_received: int = 0
    pronunciation_attempts: int = 0