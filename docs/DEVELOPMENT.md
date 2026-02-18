# VoiceForge Development Guide

## Prerequisites

- Python 3.12+
- Docker & Docker Compose
- Git

## Local Setup

```bash
# 1. Clone repository
git clone https://github.com/yourusername/voiceforge.git
cd voiceforge/backend

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up database
docker run -d --name postgres -e POSTGRES_PASSWORD=postgres -p 5432:5432 postgres:16
docker run -d --name valkey -p 6379:6379 valkey/valkey:latest

# 5. Run migrations
alembic upgrade head

# 6. Start development server
uvicorn app.main:app --reload --port 8000
```

## Running Tests

```bash
# All tests (193 tests)
python -m pytest tests/unit/ -v

# With coverage
python -m pytest tests/unit/ --cov=app --cov-report=html

# Specific module
python -m pytest tests/unit/test_core_optimizer.py -v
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
