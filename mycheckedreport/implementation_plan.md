# Final Fix for Test Infrastructure Compatibility

Deep research confirms that `torch._dynamo` (the optimization engine) uses `importlib.machinery` to inspect every module in the execution stack. When it encounters a mocked module (like `sklearn` or `transformers`) that lacks a `__spec__` attribute, it crashes.

Instead of disabling optimizations, we will **enable full compatibility** by ensuring all mocks behave like real Python 3.12 modules.

## Technical Deep Dive
- **The Root Cause**: `torch._dynamo` traces bytecode and uses `find_spec` to verify module boundaries. If a mock exists in `sys.modules` without a `__spec__`, Python's import machinery rejects it.
- **The Solution**: Use `importlib.machinery.ModuleSpec` for all mocks. This makes the mock look like a "built-in" or "namespace" module, which Torch safely ignores during tracing.

## Proposed Changes

### 1. Robust Module Mocking

#### [MODIFY] [conftest.py](file:///e:/MMm/VoiceForge-recent/backend/tests/conftest.py)
Upgrade the `create_module` helper to be fully compliant with Python 3.12 and `torch._dynamo`.

```python
def create_module(name):
    import importlib.machinery
    module = type(sys)(name)
    module.__path__ = []
    # FIX: Provide a valid ModuleSpec to satisfy torch._dynamo and importlib
    module.__spec__ = importlib.machinery.ModuleSpec(name, None, origin=None)
    module.__loader__ = None
    module.__file__ = f"<mocked_{name}>"
    return module
```

### 2. Dependency Alignment

#### [MODIFY] [Dockerfile.test](file:///e:/MMm/VoiceForge-recent/Dockerfile.test)
Add `torch` and `torchaudio` to the container. Since the project is "Production Ready", the test environment must include the core AI engine to avoid import failures during tracing.

### 3. Fallback Runner Updates

#### [MODIFY] [run_tests_standalone.py](file:///e:/MMm/VoiceForge-recent/backend/run_tests_standalone.py)
Apply the same `ModuleSpec` fix and add missing mocks for `opentelemetry` to allow this script to function as a reliable fallback.

### 4. Application Lifespan Pathing

#### [MODIFY] [main.py](file:///e:/MMm/VoiceForge-recent/backend/app/main.py)
Make the `pgvector` check conditional based on the database engine. If using SQLite (testing), skip the `CREATE EXTENSION` calls.

### 5. Enhanced Side-Effect Mocking

#### [MODIFY] [conftest.py](file:///e:/MMm/VoiceForge-recent/backend/tests/conftest.py)
Improve the `AudioSegment` mock to ensure `export` creates a physical file if requested, satisfying `FileNotFoundError` checks in tests.

## Verification Plan

### Automated Tests
1.  **Pytest (Local)**: `python -m pytest tests/unit/ -v --tb=short` -> Should now pass with Dynamo traced.
2.  **Docker (Clean)**: `docker build -f Dockerfile.test -t voiceforge-test . && docker run --rm voiceforge-test` -> Should pass with all real dependencies.

### Success Criteria
- [ ] 57 unit tests passed.
- [ ] No `ValueError: sklearn.__spec__ is None` errors.
- [ ] Torch optimizations remain enabled.
