"""
Voice AI Agent - Configuration Management
"""
import os
from functools import lru_cache
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "voice-ai-agent"
    APP_ENV: str = "development"
    SECRET_KEY: str = "change-me-in-production"
    DEBUG: bool = True

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/voice_ai_agent"
    DATABASE_SYNC_URL: str = "postgresql://postgres:postgres@localhost:5432/voice_ai_agent"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_SESSION_TTL: int = 1800  # 30 minutes

    # AI / LLM (supports OpenAI, Groq, or any OpenAI-compatible API)
    OPENAI_API_KEY: str = ""
    OPENAI_BASE_URL: str = ""  # Leave empty for OpenAI, or set to "https://api.groq.com/openai/v1" for Groq
    OPENAI_MODEL: str = "gpt-4o"
    OPENAI_TEMPERATURE: float = 0.3

    # Voice - ASR (Deepgram)
    DEEPGRAM_API_KEY: str = ""

    # Voice - TTS (ElevenLabs)
    ELEVENLABS_API_KEY: str = ""
    ELEVENLABS_VOICE_ID_EN: str = "21m00Tcm4TlvDq8ikWAM"
    ELEVENLABS_VOICE_ID_HI: str = ""
    ELEVENLABS_VOICE_ID_TA: str = ""

    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    # OpenTelemetry
    OTEL_EXPORTER_OTLP_ENDPOINT: str = "http://localhost:4317"
    OTEL_SERVICE_NAME: str = "voice-ai-agent"

    # CORS
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:3001"

    # Logging
    LOG_LEVEL: str = "INFO"

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()
