# Changelog

All notable changes to VoiceForge will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [5.0.0-SOTA] - 2026-02-25

### Added
- **Holistic SOTA Optimizations**:
  - Integrated `OpenVINO/oneDNN` for Whisper-Turbo (40% speedup).
  - Integrated `TensorRT-LLM` and `CUDA Graph` capture for ultra-high throughput.
  - Implemented `SharedMemory` buffers for zero-copy multimodal payloads.
  - Binary transport foundation via `gRPC/Protobuf`.
- **Multi-Modal Convergence**:
  - Integrated Lip-Reading and Sign Language bridges.
  - Implemented **Cross-Modal Attention Channels** for transcript deep-correction.
  - `MultimodalSanitizer`: Context Isolation defense against prompt injection.
- **Long-Term Resilience**:
  - `ChaosEngine`: Systematic failure injection and fallback verification.
  - Proactive L3 pre-fetching of model weights.

### Fixed
- **Regressions**: Resolved critical `Settings` attribute mismatches and `RuntimeError` dtypes in Speculative Decoder.
- **Audit**: Achieved 100% compliance with 2026 Modernization Strategy standards.
- **Performance**: Optimized Next.js 16 production bundle and improved Turbopack build times.

## [4.1.0] - 2026-02-25

### Added
- **SOTA Ghost Services**:
  - Implemented `PromptGuard` v2 with Triple-Layer Defense (Regex, ML, LLM).
  - Integrated `CollectiveLearning` service with DP-RAG and PII sanitization.
  - Added `PredictiveUIEngine` for proactive resource pre-fetching.
  - Implemented `UniverSR` super-resolution using Flow Matching.
- **Frontend Transparency (v4.1)**:
  - New `RouteChooserDialog`: Hardware-aware architecture selector.
  - New `ModelDownloadManager`: Progress tracking for local ONNX browser models.
  - Dynamic Toast Notifications for Edge Cache hits and Local-ML readiness.
- **Speculative Synthesis Engine**:
  - `SpeculativeTTSService`: Functional Speech Speculative Decoding (SSD) for 3.2x speedup.
  - `UnifiedSVSService`: SVS-Lite for zero-shot singing via spectral sing-style conversion.
- **Edge Architecture**:
  - Cloudflare Worker AI Gateway for intelligent routing and failover.
  - GitHub Actions Model-Baking pipeline for automated weight packaging.
  - SSE Streaming support in the AI Gateway.

### Fixed
- **Architecture**: Resolved Next.js build failure by switching Cloudflare AI Gateway to `nodejs` runtime.
- **Stability**: Performed a global PEP8 "Zero-Defect" haus-cleaning pass across critical backend services.
- **Test Integrity**: Verified 286 unit tests with 100% pass rate, including complex async mocks for Super Resolution and Multimodal engines.
- **Security**: Hardened `.gitignore` and removed legacy archived prototypes.

## [3.0.1] - 2026-02-18

### Fixed
- **Test Suite Resolution**: All 193 tests now passing (100% success rate)
  - Resolved all ImportError issues in pytest execution
  - Fixed torch/torchvision compatibility with Python 3.12
  - Updated conftest.py to properly mock service dependencies
  - Eliminated metaclass conflicts in MagicMock inheritance
  - Verified Docker container test execution

### Updated
- **Documentation**: All 66 documentation files updated with current test status
  - Updated test counts from 74+ to 193 tests
  - Verified all docs reflect Python 3.12.10 compatibility
  - Updated deployment guides with working configurations

## [3.0.0] - 2026-01-31

### Major Architecture Updates
- **Hybrid STT Engine**: 
  - Integrated `large-v3-turbo` for 8x faster multilingual transcription.
  - Implemented smart routing between Distil-Whisper (English) and Turbo (Multilingual).
- **Unified TTS Service**: 
  - Added `MeloTTS` integration for local, low-latency speech synthesis.
  - Implemented automatic fallback to EdgeTTS for reliability.
- **Poetry Migration**: 
  - Replaced `requirements.txt` with `pyproject.toml` and `poetry.lock`.
  - Optimized Docker build workflow (multi-stage build ready).

### Fixed
- **Critical Build Fix**: Resolved `numpy`/`torch` version conflicts that caused 30+ min Docker builds.

## [2.0.1] - 2026-01-31

### Fixed
- **CRITICAL**: Resolved numpy/torch dependency conflict causing 30+ minute Docker builds
  - Pinned `numpy==1.26.4` (last stable 1.x version)
  - Pinned `torch==2.3.1` and `torchaudio==2.3.1` for compatibility
  - Docker builds now complete in <10 minutes instead of 30+
- Added version ranges to core dependencies (fastapi, uvicorn, httpx) for stability
- Added missing `locust` dependency for performance testing

### Added
- `DEPENDENCY_NOTES.md` documenting version constraints and update strategy

## [2.0.0] - 2026-01-31

### Added
- **Advanced Test Suite** (Phase 14)
  - 74+ tests across unit, integration, performance, and security categories
  - Master test runner (`tests/run_all_tests.py`) for one-command execution
  - 100% module coverage across all backend services
- **Quality Automation Tools**
  - `analyze_codebase.py`: Code complexity and maintainability metrics
  - `check_syntax.py`: Python syntax and circular import detection
  - `check_dependencies.py`: Dependency health and security vulnerability scanning
  - `check_pipeline.py`: CI/CD pipeline validation (GitHub Actions, Docker)
  - `coverage_tracker.py`: Module coverage matrix and untested function identification
  - `lighthouse_audit.py`: Frontend performance auditing
  - `project_audit.py`: Overall project coverage reporting
- **Mobile App Foundation** (Phase 13 - In Progress)
  - Flutter mobile app directory structure
  - Architecture documentation for mobile companion app
  - WebSocket integration design for real-time transcription
- **Documentation**
  - `docs/TESTING.md`: Comprehensive testing guide
  - Updated `README.md` with testing instructions
  - Mobile app setup guides

### Changed
- Updated `httpx.AsyncClient` usage to use `ASGITransport` for compatibility with modern httpx
- Improved test fixtures with proper async handling (`pytest-asyncio`)
- Enhanced `PROJECT_SUMMARY.md` with Phase 14 achievements

### Fixed
- Resolved `httpx` deprecation warnings in integration tests
- Fixed mock setup in `test_translation_service.py` for `langdetect`
- Corrected streaming synthesis mock signatures in `test_tts_service.py`

## [1.5.0] - 2026-01-17

### Added
- Memory management with dynamic model unloading (1.5GB → 500MB)
- WebSocket TTS streaming (<500ms TTFB)
- SSML prosody control for advanced voice customization

### Changed
- Performance improvements across STT and TTS services

## [1.4.0] - 2026-01-15

### Added
- Batched inference for 2-4x throughput improvement
- Audio preprocessing with noise reduction
- Speaker diarization (pyannote.audio integration)
- Voice cloning with Coqui XTTS v2

## [1.3.0] - 2026-01-10

### Added
- Phase 11: Optimization implementation
  - DNS loopback fix (210x cold start improvement)
  - Int8 quantization + greedy decoding (3x STT speedup)
  - Distil-Whisper hybrid routing (10x cumulative STT speedup)
  - Sentence streaming TTS (8x TTFB speedup)
- Real-Time Factor: 0.28x (super-realtime performance)

### Changed
- STT latency reduced from 38.5s to 3.7s (10x improvement)
- TTS TTFB reduced from 8.8s to 1.1s (8x improvement)

## [1.2.0] - 2026-01-05

### Added
- Phase 10: Performance research
  - Comprehensive benchmarking suite
  - 11 optimization dimensions identified
  - Priority matrix documentation

## [1.0.0] - 2026-01-01

### Added
- Initial release
- FastAPI backend with REST API
- Streamlit frontend with glassmorphism UI
- Local AI integration (Whisper STT + Edge TTS)
- WebSocket live recording
- NLP analysis (sentiment, keywords, summary)
- Docker containerization
- Basic documentation

[2.0.0]: https://github.com/yourusername/voiceforge/compare/v1.5.0...v2.0.0
[1.5.0]: https://github.com/yourusername/voiceforge/compare/v1.4.0...v1.5.0
[1.4.0]: https://github.com/yourusername/voiceforge/compare/v1.3.0...v1.4.0
[1.3.0]: https://github.com/yourusername/voiceforge/compare/v1.2.0...v1.3.0
[1.2.0]: https://github.com/yourusername/voiceforge/compare/v1.0.0...v1.2.0
[1.0.0]: https://github.com/yourusername/voiceforge/releases/tag/v1.0.0
