# VoiceForge Testing Guide

## Test Suite Overview

- **Total Tests:** 209 (193 unit + 16 integration)
- **Status:** ✅ All passing
- **Coverage:** ~41% (improving)
- **Execution Time:** ~4 seconds (unit), ~11 seconds (integration)

## Running Tests

### Local Development

```bash
# Run all unit tests (209 tests)
python -m pytest tests/unit/ -v

# Run integration tests (16 tests)
python -m pytest tests/integration/ -v

# Run all tests
python -m pytest tests/ -v

# Quick run (no verbose)
python -m pytest tests/unit/ -q

# With coverage report
python -m pytest tests/unit/ --cov=app --cov-report=term-missing
```

### Inference & Connectivity Tests

```bash
# Test STT, TTS, GPU, Ollama
python test_inference.py

# Test WebSocket streaming
python test_websocket.py

# Test advanced features
python test_advanced.py
```

### Test Categories

| Category | Count | Files |
|----------|-------|-------|
| Unit Tests | 193 | `test_core_*.py`, `test_*_service.py` |
| Integration Tests | 16 | `test_api_integration.py`, `test_e2e_full_flow.py` |
| Core Systems | 89 | `test_core_*.py` |
| Services | 67 | `test_*_service.py` |
| Audio Processing | 15 | `test_audio.py`, `test_export.py` |
| Security | 12 | `test_security_service.py` |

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
- `test_audio.wav` - STT inference test file

## Performance Benchmarks

Verified test results on GTX 1060 6GB:

| Test | Result | Status |
|------|--------|--------|
| STT Inference | 0.73s | ✅ |
| TTS Inference | 4.54s (first) | ✅ |
| GPU Memory | 0.58GB allocated | ✅ |
| WebSocket | Connected | ✅ |
| Ollama | Running | ✅ |
