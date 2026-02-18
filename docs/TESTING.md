# VoiceForge Testing Guide

## Test Suite Overview

- **Total Tests:** 193
- **Status:** ✅ All passing
- **Coverage:** ~41% (improving)
- **Execution Time:** ~4 seconds

## Running Tests

### Local Development

```bash
# Run all tests
python -m pytest tests/unit/ -v

# Quick run (no verbose)
python -m pytest tests/unit/ -q

# With coverage report
python -m pytest tests/unit/ --cov=app --cov-report=term-missing
```

### Test Categories

| Category | Count | Files |
|----------|-------|-------|
| Core Systems | 89 | `test_core_*.py` |
| Services | 67 | `test_*_service.py` |
| Audio Processing | 15 | `test_audio.py`, `test_export.py` |
| Security | 12 | `test_security_service.py` |
| Utilities | 10 | `test_basic_functionality.py` |

## GitHub Actions CI

**File:** `.github/workflows/ci.yml` 

```yaml
name: Test Suite
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run tests
        run: |
          docker-compose run --rm backend python tests/run_all_tests.py
```

## Writing New Tests

```python
# Example test structure
import pytest
from app.services.stt import STTService

@pytest.fixture
def stt_service():
    return STTService()

def test_stt_transcribe_audio(stt_service):
    # Arrange
    audio_path = "tests/fixtures/sample.mp3"
    
    # Act
    result = stt_service.transcribe(audio_path)
    
    # Assert
    assert result.text is not None
    assert result.confidence > 0.5
    assert len(result.segments) > 0
```

## Test Fixtures

Place test audio files in `tests/fixtures/`:
- `sample.mp3` - Short English audio
- `sample_noisy.mp3` - Noisy environment audio
- `sample_multispeaker.mp3` - Multi-speaker audio
