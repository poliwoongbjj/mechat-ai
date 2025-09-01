from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.routers import auth, chat, progress
from app.db.init_db import create_db_and_tables

app = FastAPI(
    title="Language Learning API",
    description="Backend API for language learning app with AI integration",
    version="1.0.0"
)

@app.on_event("startup")
async def startup_event():
    create_db_and_tables()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth", tags=["authentication"])
app.include_router(chat.router, prefix="/chat", tags=["chat"])
app.include_router(progress.router, prefix="/progress", tags=["progress"])

@app.get("/")
async def root():
    return {"message": "Language Learning API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}