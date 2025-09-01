from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from ..core.database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    
    # Learning preferences
    target_language = Column(String, nullable=False)
    proficiency_level = Column(String, default="beginner")
    learning_focus = Column(String, default="conversation")
    formality_preference = Column(String, default="mixed")
    script_preference = Column(String, default="simplified")
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    chat_sessions = relationship("ChatSession", back_populates="user")
    progress_records = relationship("ProgressRecord", back_populates="user")

class ChatSession(Base):
    __tablename__ = "chat_sessions"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    topic = Column(String)
    difficulty_level = Column(String, default="intermediate")
    is_active = Column(Boolean, default=True)
    message_count = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="chat_sessions")
    messages = relationship("ChatMessage", back_populates="session")

class ChatMessage(Base):
    __tablename__ = "chat_messages"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String, ForeignKey("chat_sessions.id"), nullable=False)
    content = Column(Text, nullable=False)
    role = Column(String, nullable=False)  # "user" or "assistant"
    language = Column(String, nullable=False)
    audio_url = Column(String)
    
    # Store corrections and vocabulary as JSON
    corrections = Column(JSON, default=list)
    vocabulary_notes = Column(JSON, default=list)
    
    # Timestamp
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    session = relationship("ChatSession", back_populates="messages")

class ProgressRecord(Base):
    __tablename__ = "progress_records"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    
    # Progress metrics
    session_count = Column(Integer, default=0)
    total_messages = Column(Integer, default=0)
    words_learned = Column(Integer, default=0)
    corrections_made = Column(Integer, default=0)
    
    # Streak tracking
    current_streak = Column(Integer, default=0)
    longest_streak = Column(Integer, default=0)
    last_activity_date = Column(DateTime(timezone=True))
    
    # Learning analytics
    proficiency_score = Column(Integer, default=0)  # 0-100
    vocabulary_strength = Column(JSON, default=dict)  # word -> strength score
    grammar_areas = Column(JSON, default=dict)  # area -> proficiency
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="progress_records")

class VocabularyItem(Base):
    __tablename__ = "vocabulary_items"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    
    # Vocabulary data
    word = Column(String, nullable=False)
    definition = Column(Text, nullable=False)
    pronunciation = Column(String)
    example_sentence = Column(Text)
    difficulty_level = Column(String, default="intermediate")
    language = Column(String, nullable=False)
    
    # Learning metrics
    times_seen = Column(Integer, default=1)
    times_correct = Column(Integer, default=0)
    last_reviewed = Column(DateTime(timezone=True), server_default=func.now())
    mastery_level = Column(Integer, default=0)  # 0-5
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    user = relationship("User")