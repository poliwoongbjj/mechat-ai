# Language Learning App - API Integration Architecture

## System Architecture Overview

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Mobile App    │    │   Backend API   │    │   AI Services   │
│   (Kotlin)      │◄──►│   (Python)      │◄──►│   (OpenAI/etc)  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
│                      │                      │
│ - UI/UX              │ - Request routing    │ - Language models
│ - Audio recording    │ - Authentication     │ - TTS/STT
│ - Local caching      │ - Session management │ - Translation
│ - Progress tracking  │ - Rate limiting      │
└─────────────────     └─────────────────     └─────────────────
```

## Backend API Design (Python + FastAPI)

### Core Components

#### 1. Main Application Structure
```
language_app/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── models/
│   │   ├── user.py
│   │   ├── conversation.py
│   │   └── progress.py
│   ├── services/
│   │   ├── ai_service.py
│   │   ├── speech_service.py
│   │   └── translation_service.py
│   ├── routers/
│   │   ├── auth.py
│   │   ├── chat.py
│   │   └── progress.py
│   └── core/
│       ├── config.py
│       └── security.py
├── requirements.txt
└── docker-compose.yml
```

#### 2. Key API Endpoints

**Authentication & User Management**
```
POST /auth/register
POST /auth/login
GET /auth/me
```

**Chat & Conversation**
```
POST /chat/message          # Send text message
POST /chat/voice            # Send voice message
GET /chat/history/{session_id}
POST /chat/new-session
```

**Speech Services**
```
POST /speech/text-to-speech
POST /speech/speech-to-text
POST /speech/pronunciation-check
```

**Progress & Analytics**
```
GET /progress/stats
POST /progress/update
GET /progress/vocabulary
```

#### 3. AI Service Integration Layer

**Multi-Provider Support**
- Primary: OpenAI GPT-4 for conversational AI
- Fallback: Anthropic Claude or Google PaLM
- Specialized: Azure Cognitive Services for speech
- Translation: Google Translate API

**Language-Specific Prompts**
- Korean: Include honorific level context
- Chinese: Specify simplified/traditional preference
- Both: Cultural context integration

## Mobile App Design (Kotlin/Android)

### Architecture Pattern: MVVM + Repository

#### 1. Project Structure
```
app/src/main/java/com/yourapp/languagelearner/
├── ui/
│   ├── chat/
│   │   ├── ChatFragment.kt
│   │   ├── ChatViewModel.kt
│   │   └── ChatAdapter.kt
│   ├── progress/
│   │   ├── ProgressFragment.kt
│   │   └── ProgressViewModel.kt
│   └── settings/
├── data/
│   ├── api/
│   │   ├── ApiService.kt
│   │   └── ChatApiService.kt
│   ├── repository/
│   │   ├── ChatRepository.kt
│   │   └── UserRepository.kt
│   ├── local/
│   │   ├── AppDatabase.kt
│   │   ├── ConversationDao.kt
│   │   └── entities/
│   └── models/
├── utils/
│   ├── AudioRecorder.kt
│   ├── AudioPlayer.kt
│   └── NetworkUtils.kt
└── di/
    └── AppModule.kt
```

#### 2. Core Dependencies (build.gradle.kts)
```kotlin
// Networking
implementation("com.squareup.retrofit2:retrofit:2.9.0")
implementation("com.squareup.retrofit2:converter-gson:2.9.0")
implementation("com.squareup.okhttp3:logging-interceptor:4.12.0")

// Architecture
implementation("androidx.lifecycle:lifecycle-viewmodel-ktx:2.7.0")
implementation("androidx.navigation:navigation-fragment-ktx:2.7.4")

// Database
implementation("androidx.room:room-runtime:2.6.0")
implementation("androidx.room:room-ktx:2.6.0")

// Audio
implementation("androidx.media3:media3-exoplayer:1.2.0")

// UI
implementation("androidx.compose.ui:ui:1.5.4")
implementation("androidx.compose.material3:material3:1.1.2")
```

## Data Models

### Backend Models (Python)
```python
# User conversation context
class ConversationContext:
    user_id: str
    target_language: str  # "korean" or "chinese"
    proficiency_level: str  # "beginner", "intermediate", "advanced"
    learning_focus: str  # "conversation", "grammar", "vocabulary"
    formality_preference: str  # For Korean: "formal", "informal", "mixed"
    script_preference: str  # For Chinese: "simplified", "traditional", "both"

# Message structure
class ChatMessage:
    id: str
    session_id: str
    content: str
    role: str  # "user" or "assistant"
    language: str
    audio_url: Optional[str]
    corrections: Optional[List[Correction]]
    vocabulary_notes: Optional[List[VocabularyNote]]
    timestamp: datetime
```

### Mobile Models (Kotlin)
```kotlin
data class ChatMessage(
    val id: String,
    val content: String,
    val role: MessageRole,
    val language: Language,
    val audioUrl: String? = null,
    val corrections: List<Correction> = emptyList(),
    val vocabularyNotes: List<VocabularyNote> = emptyList(),
    val timestamp: Long
)

enum class Language { KOREAN, CHINESE }
enum class MessageRole { USER, ASSISTANT }
```

## API Integration Flow

### 1. Text Conversation Flow
```
Mobile App → Backend API → AI Service
1. User types message
2. App sends POST /chat/message
3. Backend formats prompt with context
4. AI service returns response
5. Backend processes and stores
6. Response sent back to mobile
```

### 2. Voice Conversation Flow
```
Mobile App → Backend API → Speech + AI Services
1. User records audio
2. App sends POST /chat/voice
3. Backend converts speech-to-text
4. Text processed through AI service
5. Response converted to speech
6. Both text and audio returned
```

## Configuration Management

### Environment Variables
```python
# .env file
OPENAI_API_KEY=your_key
AZURE_SPEECH_KEY=your_key
AZURE_SPEECH_REGION=eastus
GOOGLE_TRANSLATE_KEY=your_key
DATABASE_URL=postgresql://...
REDIS_URL=redis://localhost:6379
JWT_SECRET=your_secret
```

### API Rate Limiting & Caching
- Redis for session caching
- Rate limiting per user/endpoint
- Conversation context caching
- Audio file caching strategy

## Security Considerations

1. **Authentication**: JWT tokens with refresh mechanism
2. **API Keys**: Server-side only, never in mobile app
3. **Data Privacy**: Encrypt stored conversations
4. **Rate Limiting**: Prevent API abuse
5. **Input Validation**: Sanitize all user inputs

## Deployment Strategy

### Backend
- Docker containers for easy deployment
- Environment-specific configs
- Health check endpoints
- Logging and monitoring setup

### Mobile
- Staged rollout capability
- Feature flags for A/B testing
- Crash reporting integration
- Analytics for usage patterns

## Next Steps for Implementation

1. **Week 1**: Set up basic FastAPI backend with OpenAI integration
2. **Week 2**: Create Android app with basic chat UI
3. **Week 3**: Integrate speech-to-text and text-to-speech
4. **Week 4**: Add language-specific features and testing