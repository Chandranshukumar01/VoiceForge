# VoiceForge Development Guide

## Prerequisites

- Python 3.12+ (Windows/Linux/macOS)
- Docker & Docker Compose (optional, for PostgreSQL/Valkey)
- Git
- For Windows GPU: NVIDIA GPU with CUDA 12.4 support

## Local Setup (Windows with GPU)

```powershell
# 1. Clone repository
git clone https://github.com/yourusername/voiceforge.git
cd voiceforge/backend

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate

# 3. Install PyTorch with CUDA 12.4 (CRITICAL)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu124

# 4. Install dependencies
pip install -r requirements.txt

# 5. Download and install ffmpeg
# - Download from: https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.7z
# - Extract to: C:\ffmpeg
# - Add C:\ffmpeg\bin to system PATH
# - Verify: ffmpeg -version

# 6. Install Ollama for Voice Agent
# Download from https://ollama.com/download/windows
# Or: winget install Ollama.Ollama

# 7. Set up environment
Copy-Item .env.example .env
# Edit .env and set:
# VOICEFORGE_SECRET_KEY=your-secure-key-here
# DATABASE_URL=sqlite:///./voiceforge.db
# DEBUG=true

# 8. Start Ollama (in separate terminal)
ollama serve
ollama pull llama3.2:3b

# 9. Run database migrations (if using PostgreSQL)
# alembic upgrade head

# 10. Start development server
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

## Running Tests

```bash
# All tests (209 tests)
python -m pytest tests/unit/ -v

# Integration tests (16 tests)
python -m pytest tests/integration/ -v

# Quick run (no verbose)
python -m pytest tests/unit/ -q

# With coverage report
python -m pytest tests/unit/ --cov=app --cov-report=term-missing

# Inference testing
python test_inference.py

# WebSocket testing
python test_websocket.py
```

## Project Structure

```
backend/
├── app/
│   ├── api/              # Routes
│   ├── core/             # Business logic
│   ├── models/           # Database models
│   ├── services/         # AI services
│   └── db/               # Database config
├── tests/
│   └── unit/             # 193 tests
├── requirements.txt
└── Dockerfile
```

## Adding New Features

1. **Create branch:** `git checkout -b feature/new-feature` 
2. **Write tests first** (TDD approach)
3. **Implement feature** in `app/services/` 
4. **Add API endpoint** in `app/api/routes/` 
5. **Update documentation**
6. **Run full test suite:** `pytest tests/unit/` 
7. **Submit PR**

## Code Style

```bash
# Format code
black app/ tests/
isort app/ tests/

# Type checking
mypy app/

# Linting
flake8 app/ tests/
```

## Pre-commit Hooks

```bash
pip install pre-commit
pre-commit install

# Run manually
pre-commit run --all-files
```
