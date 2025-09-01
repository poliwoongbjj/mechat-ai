from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import desc

from . import models
from ..models import user as user_schemas
from ..models import conversation as conversation_schemas
from ..models import progress as progress_schemas
from ..core.security import get_password_hash, verify_password

# User CRUD operations
def get_user(db: Session, user_id: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.email == email).first()

def get_user_by_username(db: Session, username: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.username == username).first()

def create_user(db: Session, user: user_schemas.UserCreate) -> models.User:
    hashed_password = get_password_hash(user.password)
    db_user = models.User(
        email=user.email,
        username=user.username,
        hashed_password=hashed_password,
        target_language=user.target_language,
        proficiency_level=user.proficiency_level,
        learning_focus=user.learning_focus,
        formality_preference=user.formality_preference,
        script_preference=user.script_preference
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def update_user(db: Session, user_id: str, user_update: user_schemas.UserUpdate) -> Optional[models.User]:
    db_user = get_user(db, user_id)
    if not db_user:
        return None
    
    update_data = user_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_user, field, value)
    
    db.commit()
    db.refresh(db_user)
    return db_user

def authenticate_user(db: Session, username: str, password: str) -> Optional[models.User]:
    user = get_user_by_username(db, username)
    if not user:
        user = get_user_by_email(db, username)
    if not user or not verify_password(password, user.hashed_password):
        return None
    return user

# Chat Session CRUD operations
def create_chat_session(db: Session, session: conversation_schemas.ChatSessionCreate) -> models.ChatSession:
    db_session = models.ChatSession(**session.model_dump())
    db.add(db_session)
    db.commit()
    db.refresh(db_session)
    return db_session

def get_chat_session(db: Session, session_id: str) -> Optional[models.ChatSession]:
    return db.query(models.ChatSession).filter(models.ChatSession.id == session_id).first()

def get_user_chat_sessions(db: Session, user_id: str, limit: int = 50) -> List[models.ChatSession]:
    return db.query(models.ChatSession)\
        .filter(models.ChatSession.user_id == user_id)\
        .order_by(desc(models.ChatSession.created_at))\
        .limit(limit).all()

def update_chat_session_message_count(db: Session, session_id: str) -> Optional[models.ChatSession]:
    db_session = get_chat_session(db, session_id)
    if db_session:
        db_session.message_count += 1
        db.commit()
        db.refresh(db_session)
    return db_session

# Chat Message CRUD operations
def create_chat_message(db: Session, message: conversation_schemas.ChatMessageCreate) -> models.ChatMessage:
    db_message = models.ChatMessage(**message.model_dump())
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    
    # Update session message count
    update_chat_session_message_count(db, message.session_id)
    
    return db_message

def get_chat_messages(db: Session, session_id: str, limit: int = 100) -> List[models.ChatMessage]:
    return db.query(models.ChatMessage)\
        .filter(models.ChatMessage.session_id == session_id)\
        .order_by(models.ChatMessage.timestamp)\
        .limit(limit).all()

def get_recent_chat_messages(db: Session, user_id: str, limit: int = 50) -> List[models.ChatMessage]:
    return db.query(models.ChatMessage)\
        .join(models.ChatSession)\
        .filter(models.ChatSession.user_id == user_id)\
        .order_by(desc(models.ChatMessage.timestamp))\
        .limit(limit).all()

# Progress CRUD operations
def get_user_progress(db: Session, user_id: str) -> Optional[models.ProgressRecord]:
    return db.query(models.ProgressRecord).filter(models.ProgressRecord.user_id == user_id).first()

def create_progress_record(db: Session, user_id: str) -> models.ProgressRecord:
    db_progress = models.ProgressRecord(user_id=user_id)
    db.add(db_progress)
    db.commit()
    db.refresh(db_progress)
    return db_progress

def update_progress_stats(
    db: Session, 
    user_id: str,
    session_increment: int = 0,
    message_increment: int = 0,
    words_learned_increment: int = 0,
    corrections_increment: int = 0
) -> Optional[models.ProgressRecord]:
    db_progress = get_user_progress(db, user_id)
    if not db_progress:
        db_progress = create_progress_record(db, user_id)
    
    db_progress.session_count += session_increment
    db_progress.total_messages += message_increment
    db_progress.words_learned += words_learned_increment
    db_progress.corrections_made += corrections_increment
    
    db.commit()
    db.refresh(db_progress)
    return db_progress

# Vocabulary CRUD operations
def create_vocabulary_item(db: Session, vocab_item: dict, user_id: str) -> models.VocabularyItem:
    db_vocab = models.VocabularyItem(
        user_id=user_id,
        **vocab_item
    )
    db.add(db_vocab)
    db.commit()
    db.refresh(db_vocab)
    return db_vocab

def get_user_vocabulary(db: Session, user_id: str, language: str = None, limit: int = 100) -> List[models.VocabularyItem]:
    query = db.query(models.VocabularyItem).filter(models.VocabularyItem.user_id == user_id)
    if language:
        query = query.filter(models.VocabularyItem.language == language)
    return query.order_by(desc(models.VocabularyItem.created_at)).limit(limit).all()

def update_vocabulary_review(db: Session, vocab_id: str, correct: bool = True) -> Optional[models.VocabularyItem]:
    db_vocab = db.query(models.VocabularyItem).filter(models.VocabularyItem.id == vocab_id).first()
    if db_vocab:
        db_vocab.times_seen += 1
        if correct:
            db_vocab.times_correct += 1
            if db_vocab.mastery_level < 5:
                db_vocab.mastery_level += 1
        else:
            if db_vocab.mastery_level > 0:
                db_vocab.mastery_level -= 1
        
        db.commit()
        db.refresh(db_vocab)
    return db_vocab