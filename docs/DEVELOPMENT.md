# VoiceForge Development Guide

Guide for contributing to VoiceForge v1.0.

---

## Table of Contents

1. [Getting Started](#getting-started)
2. [Development Workflow](#development-workflow)
3. [Project Structure](#project-structure)
4. [Adding Features](#adding-features)
5. [Code Standards](#code-standards)
6. [Pull Request Process](#pull-request-process)

---

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js 18+
- Docker & Docker Compose
- Git

### Initial Setup

```bash
# 1. Fork and clone
git clone https://github.com/yourusername/voiceforge.git
cd voiceforge

# 2. Create .env file
cp .env.example .env
# Edit .env with your settings

# 3. Start with Docker (recommended for first time)
docker-compose up -d

# 4. Verify everything works
curl http://localhost:8000/health
```

### Local Development Environment

```bash
# Terminal 1: Backend
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload

# Terminal 2: Frontend
cd frontend-v2
npm install
npm start

# Terminal 3: Workers
cd backend
source venv/bin/activate
huey_consumer.py app.workers.huey_tasks.huey -w 4
```

---

## Development Workflow

### Branch Strategy

```bash
# Create feature branch
git checkout -b feature/my-new-feature

# Make changes
# ... edit files ...

# Commit with conventional commits
git commit -m "feat: add voice cloning support"

# Push and create PR
git push origin feature/my-new-feature
```

### Commit Message Format

We follow [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <subject>

<body>

<footer>
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation only
- `style`: Code style (formatting)
- `refactor`: Code refactoring
- `perf`: Performance improvement
- `test`: Adding tests
- `chore`: Maintenance tasks

Examples:
```
feat(stt): add support for 16kHz audio input
fix(tts): resolve memory leak in streaming
perf(cache): implement multi-tier caching
docs(api): update WebSocket documentation
```

---

## Project Structure

```
voiceforge/
├── backend/
│   ├── app/
│   │   ├── api/              # API routes
│   │   │   ├── routes/
│   │   │   └── deps.py
│   │   ├── controllers/    # Business logic
│   │   ├── services/       # Core services
│   │   │   ├── stt_service.py
│   │   │   ├── tts_service.py
│   │   │   └── nlp_service.py
│   │   ├── models/         # Database models
│   │   ├── core/           # Shared components
│   │   │   ├── config.py
│   │   │   ├── security.py
│   │   │   └── cache.py
│   │   └── workers/        # Background tasks
│   ├── tests/
│   │   ├── unit/
│   │   ├── integration/
│   │   └── conftest.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend-v2/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   └── App.tsx
│   ├── public/
│   └── package.json
├── deploy/
│   ├── docker/
│   ├── k8s/
│   └── terraform/
├── docs/                   # Documentation
├── docker-compose.yml
└── README.md
```

---

## Adding Features

### Adding a New API Endpoint

1. **Create route** in `backend/app/api/routes/`:

```python
# backend/app/api/routes/my_feature.py
from fastapi import APIRouter, Depends
from app.api.deps import get_current_user

router = APIRouter()

@router.post("/my-feature")
async def my_feature(
    data: MyFeatureRequest,
    user: User = Depends(get_current_user)
):
    """Process my feature."""
    result = await process_feature(data)
    return result
```

2. **Add to main router** in `backend/app/main.py`:

```python
from app.api.routes import my_feature

app.include_router(my_feature.router, prefix="/api/v1/my-feature")
```

3. **Add tests** in `backend/tests/unit/test_my_feature.py`:

```python
def test_my_feature(client):
    response = client.post("/api/v1/my-feature", json={"key": "value"})
    assert response.status_code == 200
```

### Adding a New AI Model

1. **Create service** in `backend/app/services/`:

```python
# backend/app/services/my_model_service.py
import torch
from transformers import AutoModel

class MyModelService:
    def __init__(self):
        self.model = None
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    
    def load_model(self):
        if self.model is None:
            self.model = AutoModel.from_pretrained("my-model")
            self.model.to(self.device)
    
    async def predict(self, input_data):
        self.load_model()
        with torch.no_grad():
            result = self.model(input_data)
        return result

# Singleton instance
_my_model_service = None

def get_my_model_service():
    global _my_model_service
    if _my_model_service is None:
        _my_model_service = MyModelService()
    return _my_model_service
```

2. **Add to requirements**:

```bash
# Add model dependencies
pip install transformers torch
pip freeze > requirements.txt
```

3. **Create API endpoint** (see above)

4. **Add tests**

### Adding Frontend Components

1. **Create component** in `frontend-v2/src/components/`:

```typescript
// frontend-v2/src/components/MyComponent.tsx
import React from 'react';

interface MyComponentProps {
  title: string;
  onAction: () => void;
}

export const MyComponent: React.FC<MyComponentProps> = ({ title, onAction }) => {
  return (
    <div className="p-4 bg-white rounded shadow">
      <h2 className="text-xl font-bold">{title}</h2>
      <button 
        onClick={onAction}
        className="mt-2 px-4 py-2 bg-blue-500 text-white rounded"
      >
        Action
      </button>
    </div>
  );
};
```

2. **Add to page**:

```typescript
// frontend-v2/src/pages/MyPage.tsx
import { MyComponent } from '../components/MyComponent';

export const MyPage = () => {
  return (
    <div>
      <MyComponent 
        title="My Feature" 
        onAction={() => console.log('Action!')} 
      />
    </div>
  );
};
```

3. **Add route** in `App.tsx`:

```typescript
<Route path="/my-page" element={<MyPage />} />
```

---

## Code Standards

### Python

We use:
- **Black** for formatting
- **isort** for import sorting
- **flake8** for linting
- **mypy** for type checking
- **pytest** for testing

```bash
# Format code
cd backend
black app tests
isort app tests

# Run linter
flake8 app tests

# Type check
mypy app

# Run tests
pytest
```

Style rules:
- Line length: 100 characters
- Use type hints everywhere
- Docstrings: Google style
- Imports: sorted by stdlib, third-party, local

Example:
```python
"""STT Service module.

This module provides speech-to-text transcription functionality
using the Whisper model.
"""

from typing import Dict, Optional
import torch
from faster_whisper import WhisperModel

from app.core.config import settings
from app.models.transcription import Transcription


class STTService:
    """Speech-to-text transcription service.
    
    Attributes:
        model: The loaded Whisper model.
        device: Compute device (cuda/cpu).
    """
    
    def __init__(self, model_size: str = "large-v3") -> None:
        """Initialize the STT service.
        
        Args:
            model_size: Whisper model size to load.
        """
        self.model_size = model_size
        self.model: Optional[WhisperModel] = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
    
    async def transcribe(
        self, 
        audio_path: str, 
        language: Optional[str] = None
    ) -> Dict[str, any]:
        """Transcribe audio file.
        
        Args:
            audio_path: Path to audio file.
            language: Optional language code.
            
        Returns:
            Dictionary containing transcription results.
            
        Raises:
            FileNotFoundError: If audio file doesn't exist.
            ValueError: If language code is invalid.
        """
        # Implementation
        pass
```

### TypeScript/React

We use:
- **ESLint** for linting
- **Prettier** for formatting
- **TypeScript** strict mode

```bash
# Format code
cd frontend-v2
npm run format

# Run linter
npm run lint

# Type check
npm run type-check
```

Style rules:
- Use functional components with hooks
- Props interfaces for all components
- No `any` types
- Semantic HTML

Example:
```typescript
// frontend-v2/src/components/TranscriptCard.tsx
import React from 'react';

interface TranscriptCardProps {
  id: number;
  text: string;
  language: string;
  createdAt: string;
  onDelete: (id: number) => void;
}

export const TranscriptCard: React.FC<TranscriptCardProps> = ({
  id,
  text,
  language,
  createdAt,
  onDelete
}) => {
  return (
    <article className="p-4 bg-white rounded shadow">
      <header className="flex justify-between items-center mb-2">
        <span className="text-sm text-gray-500">{language}</span>
        <time className="text-sm text-gray-500">{createdAt}</time>
      </header>
      <p className="text-gray-800">{text}</p>
      <footer className="mt-4">
        <button 
          onClick={() => onDelete(id)}
          className="text-red-500 hover:text-red-700"
          aria-label="Delete transcript"
        >
          Delete
        </button>
      </footer>
    </article>
  );
};
```

---

## Testing

### Running Tests

```bash
# Backend tests
cd backend
pytest                    # All tests
pytest tests/unit        # Unit tests only
pytest tests/integration # Integration tests only
pytest -v               # Verbose output
pytest --cov=app       # With coverage

# Frontend tests
cd frontend-v2
npm test                 # Interactive mode
npm test -- --watchAll   # Watch mode
npm test -- --coverage  # With coverage
```

### Writing Tests

Backend test example:
```python
# backend/tests/unit/test_stt_service.py
import pytest
from app.services.stt_service import STTService

@pytest.fixture
def stt_service():
    return STTService(model_size="tiny")

@pytest.mark.asyncio
async def test_transcribe_valid_audio(stt_service, tmp_path):
    # Create test audio file
    audio_file = tmp_path / "test.wav"
    # ... create test audio ...
    
    result = await stt_service.transcribe(str(audio_file))
    
    assert "text" in result
    assert "segments" in result
    assert result["language"] == "en"

@pytest.mark.asyncio
async def test_transcribe_invalid_file(stt_service):
    with pytest.raises(FileNotFoundError):
        await stt_service.transcribe("/nonexistent/file.wav")
```

Frontend test example:
```typescript
// frontend-v2/src/components/__tests__/TranscriptCard.test.tsx
import { render, screen, fireEvent } from '@testing-library/react';
import { TranscriptCard } from '../TranscriptCard';

describe('TranscriptCard', () => {
  const mockProps = {
    id: 1,
    text: 'Hello world',
    language: 'en',
    createdAt: '2024-01-01',
    onDelete: jest.fn()
  };

  it('renders transcript text', () => {
    render(<TranscriptCard {...mockProps} />);
    expect(screen.getByText('Hello world')).toBeInTheDocument();
  });

  it('calls onDelete when delete button clicked', () => {
    render(<TranscriptCard {...mockProps} />);
    fireEvent.click(screen.getByText('Delete'));
    expect(mockProps.onDelete).toHaveBeenCalledWith(1);
  });
});
```

---

## Pull Request Process

### Before Submitting

1. **Run all tests**:
   ```bash
   cd backend && pytest
   cd frontend-v2 && npm test
   ```

2. **Check code style**:
   ```bash
   cd backend && black --check app tests && flake8
   cd frontend-v2 && npm run lint
   ```

3. **Update documentation** if needed

4. **Add to CHANGELOG.md**

### PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] Manual testing completed

## Screenshots (if applicable)

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] Tests added/updated
- [ ] CHANGELOG.md updated
```

### Review Process

1. Automated checks (CI) must pass
2. At least 1 reviewer approval required
3. Address reviewer feedback
4. Squash commits before merge

---

## Debugging

### Backend Debugging

```python
# Add breakpoint
import pdb; pdb.set_trace()

# Or use IPython debugger
import ipdb; ipdb.set_trace()

# Or use logging
import logging
logger = logging.getLogger(__name__)
logger.debug(f"Variable value: {variable}")
```

Run with debug mode:
```bash
LOG_LEVEL=DEBUG uvicorn app.main:app --reload
```

### Frontend Debugging

```typescript
// Console logging
console.log('Debug:', variable);

// React DevTools
// Install browser extension

// Network debugging
// Check Network tab in DevTools
```

---

## Resources

- [Architecture Guide](./ARCHITECTURE.md)
- [API Reference](./API_REFERENCE.md)
- [Testing Guide](./TESTING.md)
- [Deployment Guide](./DEPLOYMENT.md)
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [React Docs](https://react.dev/)
- [Black Docs](https://black.readthedocs.io/)

---

## Getting Help

- **GitHub Issues**: Bug reports, feature requests
- **GitHub Discussions**: Questions, general discussion
- **Discord**: Real-time chat (link in README)

---

*Last Updated: February 2026 | Development Guide v1.0*
