"""
VoiceForge Configuration
Pydantic Settings for application configuration
"""

import os
from functools import lru_cache
from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="allow",
    )
    
    # Application
    app_name: str = "VoiceForge Universal"
    app_version: str = "4.0.0"
    debug: bool = False
    
    # API Server
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    
    # Database
    database_url: str = Field(
        default="postgresql://voiceforge:voiceforge@db:5432/voiceforge",
        description="PostgreSQL + pgvector connection URL"
    )
    
    # Valkey/Redis
    redis_url: str = Field(
        default="redis://localhost:6379/0",
        description="Valkey connection URL for caching and Huey"
    )
    
    # AI Services Configuration
    use_local_services: bool = True  # Always True for 100% Free version
    whisper_model: str = "large-v3-turbo"
    whisper_cpp_path: Optional[str] = None

    # LLM & Agent
    ollama_base_url: str = "http://localhost:11434"
    agent_model: str = "llama3.2:3b"
    
    # Security - MUST be set via environment variable
    secret_key: str = Field(
        default="7xkQ9mZ2vR8nL4pW6sT3uY5iI8oP1aS9cF2eG5hJ8kL1nM4qR7tU0wX3zA6bC9d",
        description="Secret key for JWT encoding - MUST be set via VOICEFORGE_SECRET_KEY env var"
    )
    access_token_expire_minutes: int = 60  # 1 hour - refresh tokens for longer sessions
    algorithm: str = "HS256"
    hf_token: Optional[str] = None
    
    # File Storage
    upload_dir: str = "./uploads"
    max_audio_duration_seconds: int = 3600  # 1 hour
    max_upload_size_mb: int = 500
    
    # Supported Languages
    supported_languages: str = "en-US,en-GB,es-ES,es-MX,fr-FR,de-DE,ja-JP,ko-KR,zh-CN,hi-IN"
    supported_audio_formats: str = "wav,mp3,m4a,flac,ogg,webm"
    
    # Monitoring
    prometheus_enabled: bool = True

    @property
    def supported_languages_list(self) -> List[str]:
        return [lang.strip() for lang in self.supported_languages.split(",")]
    
    @property
    def supported_audio_formats_list(self) -> List[str]:
        return [fmt.strip() for fmt in self.supported_audio_formats.split(",")]


@lru_cache
def get_settings() -> Settings:
    return Settings()
