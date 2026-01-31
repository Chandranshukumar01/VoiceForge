# Contributing to VoiceForge

Thank you for considering contributing to VoiceForge! This document provides guidelines for contributing to the project.

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Docker & Docker Compose
- Git

### Development Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/voiceforge.git
   cd voiceforge
   ```

2. **Install dependencies**
   ```bash
   # Backend
   cd backend
   pip install -r requirements.txt

   # Frontend
   cd ../frontend
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp backend/.env.example backend/.env
   # Edit .env with your configuration
   ```

4. **Run the application**
   ```bash
   # Using Docker (recommended)
   docker-compose up

   # OR manually
   # Terminal 1: Backend
   cd backend
   uvicorn app.main:app --reload

   # Terminal 2: Frontend
   cd frontend
   streamlit run streamlit_app.py
   ```

## 🧪 Testing

### Running Tests
```bash
cd backend

# Run all tests
python tests/run_all_tests.py

# Run specific category
pytest tests/unit -v
pytest tests/integration -v

# Run with coverage
pytest --cov=app tests/
```

### Writing Tests
- **Unit tests**: Test individual functions in `tests/unit/`
- **Integration tests**: Test API endpoints in `tests/integration/`
- **Follow existing patterns**: Check similar tests for examples

### Quality Checks
```bash
# Code quality analysis
python tests/quality/analyze_codebase.py --path app

# Dependency health
python tests/quality/check_dependencies.py

# Syntax check
python tests/quality/check_syntax.py --path app
```

## 📝 Code Style

### Python
- Follow [PEP 8](https://pep8.org/)
- Use type hints where possible
- Maximum line length: 100 characters
- Use descriptive variable names

### Example
```python
from typing import List, Optional

async def transcribe_audio(
    file_path: str,
    language: Optional[str] = None,
    quality_mode: bool = False
) -> dict:
    """
    Transcribe audio file to text.
    
    Args:
        file_path: Path to audio file
        language: Language code (auto-detect if None)
        quality_mode: Use high-quality mode with beam search
        
    Returns:
        dict: Transcription result with segments
    """
    # Implementation
    pass
```

### Formatting
We recommend using:
- `black` for code formatting
- `isort` for import sorting
- `mypy` for type checking

```bash
# Format code
black app/
isort app/

# Type check
mypy app/
```

## 🌿 Branch Strategy

### Branch Naming
- `feature/description` - New features
- `fix/description` - Bug fixes
- `docs/description` - Documentation updates
- `test/description` - Test additions/improvements

### Example
```bash
git checkout -b feature/add-voice-cloning
git checkout -b fix/tts-streaming-bug
git checkout -b docs/update-api-guide
```

## 📤 Pull Request Process

1. **Create a feature branch**
   ```bash
   git checkout -b feature/my-new-feature
   ```

2. **Make your changes**
   - Write clean, well-documented code
   - Add tests for new functionality
   - Update documentation as needed

3. **Test your changes**
   ```bash
   python tests/run_all_tests.py
   ```

4. **Commit with clear messages**
   ```bash
   git commit -m "feat: add real-time noise cancellation
   
   - Implement RNNoise integration
   - Add preprocessing pipeline
   - Add unit tests for audio processing
   - Update API documentation"
   ```

5. **Push and create PR**
   ```bash
   git push origin feature/my-new-feature
   ```

6. **PR Description Template**
   ```markdown
   ## Description
   Brief description of changes

   ## Type of Change
   - [ ] Bug fix
   - [ ] New feature
   - [ ] Documentation update
   - [ ] Performance improvement

   ## Testing
   - [ ] Unit tests added/updated
   - [ ] Integration tests added/updated
   - [ ] Manual testing performed

   ## Checklist
   - [ ] Code follows project style guidelines
   - [ ] Tests pass locally
   - [ ] Documentation updated
   - [ ] No new warnings introduced
   ```

## 🐛 Reporting Bugs

### Bug Report Template
```markdown
**Describe the bug**
A clear description of what the bug is.

**To Reproduce**
Steps to reproduce:
1. Go to '...'
2. Click on '....'
3. See error

**Expected behavior**
What you expected to happen.

**Environment:**
 - OS: [e.g. Windows 11]
 - Python version: [e.g. 3.10.5]
 - VoiceForge version: [e.g. 2.0.0]

**Additional context**
Add any other context, logs, or screenshots.
```

## 💡 Feature Requests

### Feature Request Template
```markdown
**Problem Statement**
Describe the problem this feature would solve.

**Proposed Solution**
Describe your proposed solution.

**Alternatives Considered**
What alternatives have you considered?

**Additional Context**
Any other context, mockups, or examples.
```

## 📚 Documentation

### Documentation Standards
- Use clear, concise language
- Include code examples
- Update relevant docs when changing functionality
- Add inline comments for complex logic

### Documentation Locations
- `README.md` - Project overview
- `docs/API.md` - API reference
- `docs/TESTING.md` - Testing guide
- `docs/ARCHITECTURE.md` - System architecture
- Inline docstrings - Function/class documentation

## 🏆 Recognition

Contributors will be:
- Listed in `CONTRIBUTORS.md`
- Mentioned in release notes
- Credited in the README

## 📜 License

By contributing, you agree that your contributions will be licensed under the MIT License.

## ❓ Questions?

- Open an issue for questions
- Join our discussions
- Email: your@email.com

---

**Thank you for making VoiceForge better!** 🎉
