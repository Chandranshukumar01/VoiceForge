# 🐛 Comprehensive Issue Resolution Log

This document serves as a master record of all technical challenges encountered during the development and deployment of **VoiceForge Universal**. It details the **Problem**, **Root Cause**, and **Resolution** for each issue.

---

## 🚨 Section 1: Deployment & Infrastructure (Phase 17-19)
*Focus: Docker, Hugging Face, CI/CD, and Production Runtime*

### 1.1 Docker Build Failure: `av` Package Compilation
* **Issue**: `docker build` failed with `subprocess-exited-with-error` during `pip install -r requirements.txt`.
* **Root Cause**: The `av` (PyAV) Python package requires FFmpeg development headers (`libavformat-dev`, etc.) and `pkg-config` to compile its C extensions. The base Docker image (`nvidia/cuda`) lacked these system dependencies.
* **Fix**: Updated `Dockerfile` to install `pkg-config`, `build-essential`, and full `libav*-dev` libraries via `apt-get`.
* **Result**: Docker image built successfully.

### 1.2 Hugging Face Deployment Error: File Size Limit
* **Issue**: Git push rejected because `ffmpeg.exe` (a distinct binary committed early in the project) exceeded the 10MB limit for LFS/free tier.
* **Root Cause**: Large binary file accidentally committed to git history.
* **Fix**: Used `git filter-branch` to rewrite history and permanently remove `ffmpeg.exe` from all commits.
* **Result**: Repository size reduced; push accepted.

### 1.3 Runtime Crash: `NameError: get_api_client`
* **Issue**: Clicking "Login" in the live app crashed with `NameError: name 'get_api_client' is not defined`.
* **Root Cause**: The `get_api_client` helper function was used in `frontend/streamlit_app.py` but the import statement was missing.
* **Fix**: Added `from frontend.services.api_client import get_api_client` to imports.
* **Result**: Authentication modal loads correctly.

### 1.4 CI/CD Test Failure: `ModuleNotFoundError`
* **Issue**: GitHub Actions failed with `ModuleNotFoundError: No module named 'app.models'` when running `pytest`.
* **Root Cause**: Relative imports (`from ...models`) in `backend/app/api/routes/stt.py` were ambiguous or failed resolution in the CI `sys.path` environment.
* **Fix**: Switched to explicit absolute imports (`from app.models ...`).
* **Result**: Tests pass in CI pipeline.

### 1.5 Package Name Typo
* **Issue**: `pip install` failed with `No matching distribution found for st-audiorecorder`.
* **Root Cause**: Review of `requirements.txt` revealed a typo: `st-audiorecorder` (non-existent) instead of `streamlit-audiorecorder`.
* **Fix**: Corrected the package name in all `requirements.txt` files.
* **Result**: Dependencies installed without error.

### 1.6 TTS Dependency Conflict (`TTS` vs `librosa`)
* **Issue**: Installing `TTS` caused conflicts with `librosa` on Python 3.10 due to older dependency constraints in the unmaintained `TTS` package.
* **Root Cause**: Original `coqui-ai/TTS` is unmaintained.
* **Fix**: Migrated to the community-maintained fork `coqui-tts` in `requirements.txt`.
* **Result**: Environment validates successfully on Python 3.10.

---

## ⚡ Section 2: Core Backend & Performance (Phase 1-16)
*Focus: Optimization, Latency, and Architecture*

### 2.1 STT 400 Validation Error
* **Issue**: Whisper Service threw generic 400 errors.
* **Root Cause**: Missing `confidence` field in Pydantic response model.
* **Fix**: Implemented `math.exp(avg_logprob)` to calculate confidence score.

### 2.2 Extreme TTS Latency (8.8s)
* **Issue**: `edge-tts` took nearly 9 seconds to return audio.
* **Root Cause**: The service was buffering the *entire* text before generating audio.
* **Fix**: Implemented sentence-level splitting and generator-based streaming.
* **Result**: Time-to-First-Byte (TTFB) dropped to **1.1s**.

### 2.3 Windows DNS Resolution Lag
* **Issue**: Local API requests took 2.1s cold start.
* **Root Cause**: Windows internal DNS resolver lagging on `localhost`.
* **Fix**: Hardcoded specific `127.0.0.1` IPv4 loopback address.
* **Result**: Cold start optimized to **0.01s**.

### 2.4 Slow CPU Inference (38s)
* **Issue**: Whisper model unusable on CPU (38s latency).
* **Root Cause**: Running float32 model on CPU.
* **Fix**: 
    1. Forced `int8` quantization.
    2. Enabled `beam_size=1` (greedy decoding).
    3. Implemented Distil-Whisper routing for English.
* **Result**: Latency dropped to **3.7s**.

### 2.5 "First Request" Cold Start
* **Issue**: Initial request after startup took 10s.
* **Root Cause**: Lazy loading of large ML models.
* **Fix**: Added `lifespan` handler to `main.py` to pre-warm models and cache voice lists during startup.
* **Result**: Instant first response.

---

## 📝 Configuration & Documentation

### 3.1 Missing Hugging Face Config
* **Issue**: Space stuck in "Building" loop or unrecognized app.
* **Root Cause**: `README.md` lacked the required YAML frontmatter (metadata).
* **Fix**: Added `sdk: streamlit`, `emoji`, and `color` metadata to `README.md`.
* **Result**: Space correctly identified as Streamlit app.

### 3.2 Undefined Variable in STT
* **Issue**: Code analysis revealed potential crash in `stt.py` (`return response`).
* **Root Cause**: Variable `response` was referenced but never assigned in that scope.
* **Fix**: Deleted the erroneous line.
