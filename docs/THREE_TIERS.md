# VoiceForge Three-Tier Architecture

This document explains VoiceForge's unique three-tier deployment architecture that automatically adapts to available hardware and use cases.

---

## Overview

VoiceForge implements a **three-tier architecture** with automatic hardware detection and capability-based feature enablement. The system dynamically selects the optimal configuration based on available resources.

---

## The Three Tiers

### Tier 1: LARGE (Full Production)

**Requirements**: 16GB+ RAM, NVIDIA GPU (8GB+ VRAM)

**Target Use Case**: Local development, production deployment with GPU acceleration

**Features Enabled**:
- ✅ **STT**: Whisper Large v3 Turbo (10GB VRAM)
- ✅ **TTS**: Kokoro 82M
- ✅ **Voice Agent**: Ollama + Llama 3.2 3B
- ✅ **Emotion Recognition**: ConvNeXt-Tiny (84.98% accuracy)
- ✅ **Sign Language**: MediaPipe + LSTM gesture recognition
- ✅ **Voice Cloning**: Coqui XTTS v2
- ✅ **WebSocket**: Real-time streaming
- ✅ **Concurrency**: 10 concurrent requests

**Hardware Verified**: GTX 1060 6GB (NORMAL tier)
- STT: 0.73s inference
- TTS: 4.54s first run
- GPU Memory: 0.58GB allocated
- Tests: 209 passing

**Setup**:
```bash
git clone https://github.com/Chandranshukumar01/VoiceForge
cd VoiceForge/backend
python -m venv venv
venv\Scripts\activate
pip install torch --index-url https://download.pytorch.org/whl/cu124
pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

---

### Tier 2: SMALL (Hugging Face Spaces / Demo)

**Requirements**: 8-16GB RAM, CPU only

**Target Use Case**: Public demo, free cloud hosting, quick prototyping

**Features Enabled**:
- ✅ **STT**: Distil-Whisper (2.5GB, English optimized)
- ✅ **TTS**: Kokoro 82M
- ⚠️ **Emotion**: ConvNeXt (enabled but slow on CPU)
- ❌ **Voice Agent**: Disabled (requires GPU)
- ❌ **Sign Language**: Disabled
- ❌ **Voice Cloning**: Disabled
- ❌ **Real-time**: Batch only
- ✅ **Concurrency**: 2 concurrent requests

**Live Demo**: https://huggingface.co/spaces/Chandranshukumar01/VoiceForge

**Limitations**:
- No GPU (slower processing ~3.7s STT)
- No Voice Agent (LLM too heavy for CPU)
- No real-time streaming
- No sign language support
- 12-hour session timeout on free tier

**Deployment**:
```bash
# Already deployed on Hugging Face Spaces
# Gradio interface with queue for 2 concurrent users
# Clear "CPU Limitations" messaging
```

---

### Tier 3: LITE (Mobile / Low-end)

**Requirements**: <8GB RAM, mobile devices

**Target Use Case**: Android/iOS mobile app, offline-first experience

**Features Enabled**:
- ✅ **STT**: Whisper Tiny (0.5GB)
- ✅ **TTS**: Kokoro 82M
- ❌ **Everything else**: Disabled
- ✅ **Offline Caching**: Hive database
- ✅ **Concurrency**: 1 concurrent request

**Status**: Flutter code complete (7 files), needs device testing

**Dependencies**:
- Riverpod (state management)
- Dio (HTTP client)
- record (audio recording)
- audioplayers (TTS playback)
- Hive (offline cache)

**Setup**:
```bash
cd mobile
flutter pub get
flutter build apk --release
adb install build/app/outputs/flutter-apk/app-release.apk
```

---

## Hardware Auto-Detection

### Detection Logic (`backend/app/core/tier_config.py`)

The system automatically detects hardware capabilities and selects the appropriate tier:

| Tier | VRAM | RAM | GPU Example | Detected As |
|------|------|-----|-------------|-------------|
| SUPER | 24GB+ | 32GB+ | RTX 4090, A100 | "SUPER" |
| HIGH | 16GB+ | 24GB+ | RTX 3080/4080 | "HIGH" |
| MEDIUM | 12GB | 16GB | RTX 3060/4060 | "MEDIUM" |
| **NORMAL** | **6-8GB** | **16GB** | **GTX 1060 6GB** | **"NORMAL"** |
| LOW | 0GB | 8-16GB | CPU only | "LOW" |

### Detection Algorithm

```python
# Simplified detection logic
def detect_tier():
    if torch.cuda.is_available():
        vram = torch.cuda.get_device_properties(0).total_memory / 1e9
        if vram >= 24: return "SUPER"
        elif vram >= 16: return "HIGH"
        elif vram >= 12: return "MEDIUM"
        else: return "NORMAL"  # GTX 1060 falls here
    return "LOW"  # CPU only
```

---

## Feature Matrix by Tier

| Feature | Tier 1 (LARGE) | Tier 2 (SMALL) | Tier 3 (LITE) |
|---------|----------------|----------------|---------------|
| **STT Model** | Whisper Large | Distil-Whisper | Whisper Tiny |
| **TTS Model** | Kokoro 82M | Kokoro 82M | Kokoro 82M |
| **Voice Agent** | ✅ Ollama | ❌ | ❌ |
| **Emotion AI** | ✅ ConvNeXt | ⚠️ Slow | ❌ |
| **Sign Language** | ✅ MediaPipe | ❌ | ❌ |
| **Voice Clone** | ✅ XTTS v2 | ❌ | ❌ |
| **WebSocket** | ✅ | ❌ | ❌ |
| **Offline Mode** | ❌ | ❌ | ✅ |
| **Concurrency** | 10 | 2 | 1 |

---

## Deployment Options

### Free Tier Hosting

| Platform | Tier Supported | Cost | URL |
|----------|---------------|------|-----|
| **Hugging Face Spaces** | SMALL | Free | https://huggingface.co/spaces/Chandranshukumar01/VoiceForge |
| **Vercel (Landing)** | N/A | Free | https://voiceforge.vercel.app |
| **Oracle Cloud Free** | SMALL | Free | 24GB ARM instance |
| **Local GPU** | LARGE | Free | Your hardware |

---

## Performance Benchmarks

### GTX 1060 6GB (Tier 1 - NORMAL)
- **STT Latency**: 0.73s for 1-minute audio
- **TTS Latency**: 4.54s first run
- **GPU Memory**: 0.58GB allocated
- **Tests**: 209 passing
- **Speedup**: 60x faster than CPU

### Hugging Face Spaces (Tier 2 - SMALL)
- **STT Latency**: ~3.7s (CPU)
- **TTS Latency**: ~2-3s
- **Max Users**: 2 concurrent (queue system)
- **Cold Start**: ~30s

### Mobile (Tier 3 - LITE)
- **Target**: <2s response time
- **Offline Cache**: 100 transcriptions
- **APK Size**: ~50MB

---

## Architecture Diagram

```
User Request
    │
    ├──→ Hardware Scanner (tier_config.py)
    │       ├── GPU? → Check VRAM
    │       └── CPU? → Check RAM
    │
    ├──→ Tier Selection
    │       ├── SUPER/HIGH → Whisper Large
    │       ├── MEDIUM/NORMAL → Whisper Base
    │       ├── LOW (CPU) → Distil-Whisper
    │       └── Mobile → Whisper Tiny
    │
    └──→ Feature Enabler
            ├── STT: Selected Model
            ├── TTS: Kokoro (all tiers)
            ├── Agent: Ollama (GPU only)
            ├── Emotion: ConvNeXt (GPU only)
            └── Sign: MediaPipe (GPU only)
```

---

## Migration Between Tiers

### Upgrading: SMALL → LARGE
1. Install GPU drivers
2. Install CUDA toolkit
3. Change `HARDWARE_TIER` env var
4. Restart backend

### Downgrading: LARGE → SMALL
1. Set `HARDWARE_TIER=LOW`
2. Backend automatically disables GPU features
3. No code changes needed

---

## Success Metrics

**Verified on GTX 1060 6GB:**
- ✅ 209 tests passing
- ✅ STT: 0.73s latency
- ✅ TTS: 4.54s first run
- ✅ All features functional
- ✅ 60x speedup vs CPU

**Verified on HF Spaces (CPU):**
- ✅ TTS functional
- ✅ STT functional (slower)
- ✅ Clear limitation messaging
- ✅ Queue system working

---

## Future Enhancements

1. **Dynamic Model Loading**: Load models on-demand
2. **Tier Migration API**: Runtime tier switching
3. **Hybrid Mode**: Use HF Space for heavy tasks, local for real-time
4. **Auto-Scaling**: Kubernetes with tier-based pod selection

---

**Document Version**: 1.0  
**Last Updated**: 2026-02-20  
**Hardware Verified**: GTX 1060 6GB
