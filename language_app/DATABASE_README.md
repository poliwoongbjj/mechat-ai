# Database Setup Documentation

## Overview

The language learning app now uses SQLAlchemy with SQLite as the default database. The database layer includes:

- **SQLAlchemy ORM models** for data persistence
- **Alembic migrations** for database schema management
- **CRUD operations** for database interactions
- **Pydantic schemas** for API serialization

## Database Models

### User (`users` table)
- Stores user account information, learning preferences, and settings
- Fields: id, email, username, hashed_password, target_language, proficiency_level, etc.

### ChatSession (`chat_sessions` table)
- Represents conversation sessions between user and AI tutor
- Fields: id, user_id, topic, difficulty_level, message_count, timestamps

### ChatMessage (`chat_messages` table)
- Individual messages within chat sessions
- Fields: id, session_id, content, role, language, corrections, vocabulary_notes

### ProgressRecord (`progress_records` table)
- Tracks user learning progress and statistics
- Fields: session_count, total_messages, words_learned, proficiency_score, streaks

### VocabularyItem (`vocabulary_items` table)
- Stores vocabulary words learned by users
- Fields: word, definition, pronunciation, mastery_level, review metrics

## Database Configuration

The database connection is configured in `app/core/config.py`:

```python
DATABASE_URL: str = "sqlite:///./language_app.db"  # Default SQLite
```

Environment variables in `.env`:
```
DATABASE_URL=sqlite:///./language_app.db
```

For PostgreSQL (production):
```
DATABASE_URL=postgresql://user:password@localhost/language_app
```

## File Structure

```
app/
├── core/
│   ├── database.py          # Database connection & session management
│   └── config.py           # Configuration settings
├── db/
│   ├── __init__.py         # Database exports
│   ├── models.py           # SQLAlchemy ORM models
│   ├── crud.py             # CRUD operations
│   └── init_db.py          # Database initialization
├── models/                 # Pydantic schemas for API
│   ├── user.py
│   ├── conversation.py
│   └── progress.py
└── routers/               # API endpoints
    ├── auth.py
    ├── chat.py
    └── progress.py

alembic/                   # Database migrations
├── versions/             # Migration files
└── env.py               # Alembic configuration
```

## Usage Examples

### Database Dependency Injection

```python
from fastapi import Depends
from sqlalchemy.orm import Session
from app.core.database import get_db

@router.post("/users/")
async def create_user(user: UserCreate, db: Session = Depends(get_db)):
    return crud.create_user(db=db, user=user)
```

### CRUD Operations

```python
from app.db import crud
from app.core.database import SessionLocal

# Create database session
db = SessionLocal()

# Create a user
user = crud.create_user(db, user_data)

# Get user by email
user = crud.get_user_by_email(db, "user@example.com")

# Create chat session
session = crud.create_chat_session(db, session_data)

# Add vocabulary item
vocab = crud.create_vocabulary_item(db, vocab_data, user_id)
```

## Database Operations

### Initialize Database
```bash
# Create tables (done automatically on app startup)
python -c "from app.db.init_db import init_db; init_db()"
```

### Migrations
```bash
# Create new migration
alembic revision --autogenerate -m "Description of changes"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

### Database Inspection
```bash
# Check tables (SQLite)
python -c "
import sqlite3
conn = sqlite3.connect('language_app.db')
cursor = conn.cursor()
cursor.execute('SELECT name FROM sqlite_master WHERE type=\"table\"')
print([table[0] for table in cursor.fetchall()])
conn.close()
"
```

## Next Steps

1. **Implement Authentication Endpoints** - Update auth router to use database
2. **Add Chat Functionality** - Connect chat router to database operations  
3. **Progress Tracking** - Implement progress analytics and vocabulary tracking
4. **Data Validation** - Add comprehensive input validation and error handling
5. **Testing** - Create database tests and fixtures

## Database Schema

The current schema supports:
- ✅ User management with learning preferences
- ✅ Chat sessions and message history
- ✅ Progress tracking and analytics
- ✅ Vocabulary learning and mastery
- ✅ Corrections and feedback storage

The database is now ready for the next development phase: implementing the business logic in the API endpoints.