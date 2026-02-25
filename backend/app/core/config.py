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
    app_version: str = "5.0.0-SOTA"
    debug: bool = False  # Set via VOICEFORGE_DEBUG env var; False in production
    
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
    
    # AI Services Configuration - OPTIMIZED FOR LOW RAM (8GB system, 92% used)
    use_local_services: bool = True
    whisper_model: str = "large-v3-turbo"  # 8x faster, same accuracy
    whisper_cpp_path: Optional[str] = None
    enable_trt_llm: bool = False # Section 7.1: Standardize TRT-LLM toggle
    enable_openvino: bool = True  # Section 7.2: Standardize OpenVINO toggle
    
    @property
    def ENABLE_TRT_LLM(self) -> bool: return self.enable_trt_llm
    
    @property
    def ENABLE_OPENVINO(self) -> bool: return self.enable_openvino

    # LLM & Agent
    ollama_base_url: str = "http://localhost:11434"
    agent_model: str = "llama3.2:3b"
    
    # Security - MUST be set via environment variable
    # Default to empty string to force explicit configuration
    secret_key: str = Field(
        default="",
        description="Secret key for JWT encoding - MUST be set via VOICEFORGE_SECRET_KEY env var. "
                    "Generate with: python -c 'import secrets; print(secrets.token_urlsafe(32))'"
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
    
    # CORS Configuration
    allowed_origins: str = Field(
        default="",
        description="Comma-separated list of allowed CORS origins. Empty = no CORS. Use '*' for development only."
    )

    @property
    def supported_languages_list(self) -> List[str]:
        return [lang.strip() for lang in self.supported_languages.split(",")]
    
    @property
    def supported_audio_formats_list(self) -> List[str]:
        return [fmt.strip() for fmt in self.supported_audio_formats.split(",")]


@lru_cache
def get_settings() -> Settings:
    return Settings()
