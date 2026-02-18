# Changelog

All notable changes to VoiceForge will be documented in this file.

## [4.0.0] - 2026-02-18

### Added
- **SOTA Speech AI:** Whisper Large v3 Turbo (216x RTF)
- **Neural TTS:** Kokoro 82M with streaming support
- **Voice Agent:** Real-time Jarvis mode with Pipecat + Ollama
- **VoiceRAG:** Semantic search with pgvector
- **Emotion AI:** ConvNeXt-Tiny (84.98% FER+ accuracy)
- **Voice Biometrics:** ECAPA-TDNN (0.69% EER)
- **193 Tests:** Comprehensive test suite with CI/CD
- **Documentation:** Complete 8-document professional docs

### Changed
- Migrated from Celery to Huey (10x faster)
- Replaced Redis with Valkey (open-source)
- Async-first FastAPI architecture
- Multi-tier caching system

### Security
- SafeTensors model loading (no pickle)
- Prompt injection detection
- End-to-end encryption option
- Audit logging

## [3.0.0] - 2026-01-31

### Added
- Initial STT/TTS implementation
- Basic meeting transcription
- Speaker diarization

## [2.0.0] - 2025-12-01

### Added
- Streamlit frontend
- Docker support
- Basic documentation

## [1.0.0] - 2025-06-01

### Added
- Project initialization
- Proof of concept
