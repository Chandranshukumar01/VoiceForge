# ADR-001: FastAPI over Flask for Backend

## Status
✅ Accepted

## Context
We need a REST API framework for speech processing that supports:
- Async/await for I/O-bound operations
- Automatic API documentation
- High performance
- Type safety and validation
- Modern Python (3.10+)

## Decision
Use **FastAPI** instead of Flask.

## Rationale

### Advantages of FastAPI:
| Feature | FastAPI | Flask |
|---------|---------|-------|
| **Async Support** | ✅ Native | ⚠️ Requires extensions |
| **Auto Docs** | ✅ Swagger + ReDoc | ❌ Manual |
| **Validation** | ✅ Pydantic built-in | ⚠️ WTForms/Marshmallow |
| **Performance** | ✅ High (Starlette) | ⚠️ Moderate (Werkzeug) |
| **Type Hints** | ✅ Required | ⚠️ Optional |

### Critical for this project:
1. **Audio Processing**: Async is crucial for non-blocking file uploads and transcription
2. **Interactive Docs**: `/docs` endpoint improves developer experience
3. **Validation**: Pydantic ensures type-safe API contracts
4. **WebSocket Support**: Built-in for real-time transcription

## Consequences

### Positive:
- ✅ Better performance for concurrent requests
- ✅ Automatic OpenAPI spec generation
- ✅ Type-safe request/response handling
- ✅ Growing adoption in AI/ML projects

### Negative:
- ⚠️ Slightly steeper learning curve
- ⚠️ Smaller middleware ecosystem (vs Flask)
- ⚠️ Less community resources (but improving)

## Experience Report
After implementation, FastAPI's async capabilities proved essential for:
- Handling large audio uploads without blocking
- WebSocket connections for live transcription
- Background task delegation to Celery

The auto-generated `/docs` page significantly improved API testing and debugging.

## Related Decisions
- ADR-002: Local AI vs Cloud APIs (async critical for large files)
- ADR-004: SQLite for dev, PostgreSQL for prod

## References
- [FastAPI Official Docs](https://fastapi.tiangolo.com/)
- [Benchmarks vs Flask/Django](https://www.techempower.com/benchmarks/)
