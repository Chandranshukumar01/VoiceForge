# ADR-002: Local Whisper vs Google Cloud STT

## Status
✅ Accepted

## Context
We need a Speech-to-Text solution that:
- Works offline/local for demo purposes
- Minimizes API costs for portfolio project
- Maintains high accuracy
- Supports multiple languages

## Decision
Use **Whisper (faster-whisper)** as primary STT with Google Cloud STT as optional fallback.

## Comparison

| Criteria | Whisper (Local) | Google Cloud STT |
|----------|----------------|------------------|
| **Cost** | ✅ $0 (free) | ⚠️ $0.006/15s |
| **Accuracy** | ✅ 95%+ (WER: 5.2%) | ✅ 96%+ (WER: 3.8%) |
| **Latency** | ⚠️ ~50s/min (CPU) | ✅ 1.8s/min |
| **Privacy** | ✅ Fully local | ⚠️ Cloud processing |
| **Languages** | ✅ 99+ | ✅ 125+ |
| **Internet** | ✅ Not required | ❌ Required |

## Architecture Pattern: Hybrid AI

```python
class HybridSTTService:
    def transcribe(self, audio_file, language=None):
        if config.USE_LOCAL_SERVICES:
            return self.whisper.transcribe(audio_file)  # Free
        else:
            return self.google_stt.transcribe(audio_file)  # Paid
```

### Benefits:
1. **Portfolio**: Demonstrates local AI deployment skills
2. **Cost**: $0 for unlimited transcription
3. **Flexibility**: Easy toggle to cloud for production
4. **Privacy**: Process sensitive audio locally

## Hardware Optimization

### GPU Detection:
```python
if torch.cuda.is_available():
    model = WhisperModel("small", device="cuda", compute_type="float16")
else:
    # CPU optimization: int8 quantization
    model = WhisperModel("small", device="cpu", compute_type="int8")
```

### Why int8 for CPU?
- ✅ 4x faster than float16 on CPU
- ✅ Minimal accuracy loss (<1%)
- ✅ Lower memory footprint

## Consequences

### Positive:
- ✅ **Zero API costs** for portfolio demo
- ✅ Showcases local AI deployment expertise
- ✅ Works offline
- ✅ GPU acceleration when available

### Negative:
- ⚠️ Slower than Google STT (on CPU)
- ⚠️ Requires model download (~500MB first run)
- ⚠️ CPU-intensive (fans may spin up)

## Performance Benchmarks

| File Length | Whisper (CPU) | Google Cloud |
|-------------|---------------|--------------|
| 30 seconds | ~25s | 0.6s |
| 1 minute | ~50s | 1.8s |
| 5 minutes | ~260s | 9s |

## Related Decisions
- ADR-003: Streamlit over React (local-first approach)
- ADR-001: FastAPI (async for large file processing)

## References
- [Whisper Paper](https://arxiv.org/abs/2212.04356)
- [faster-whisper GitHub](https://github.com/guillaumekln/faster-whisper)
- [Cost Comparison Analysis](../../docs/cost-analysis.md)
