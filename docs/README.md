# 🎙️ VoiceForge Universal v1.0

> **Enterprise-Grade Speech & Emotion AI Platform — 100% Free & Open Source**

[![Status](https://img.shields.io/badge/Status-Production%20Ready-brightgreen.svg)](docs/DEEP_AUDIT_REPORT.md)
[![SOTA Certified](https://img.shields.io/badge/SOTA--Certified-216x%20RTFx-green.svg)](docs/BENCHMARK_REPORT.md)
[![Emotion Accuracy](https://img.shields.io/badge/Emotion--Accuracy-84.98%25-orange.svg)](docs/AUDIT_REPORT.md)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Local First](https://img.shields.io/badge/Cloud--Free-100%25-brightgreen.svg)](docs/ARCHITECTURE.md)
[![Security](https://img.shields.io/badge/Security-A--Grade-green.svg)](docs/SECURITY_HARDENING.md)

**✅ Production Ready | ✅ 110+ Tests Passing | ✅ Zero API Costs**

VoiceForge is a production-ready, hybrid AI platform that delivers state-of-the-art accuracy in Speech-to-Text, Text-to-Speech, and Multimodal Emotion Recognition—all without a single cent in API costs.

---

## 🚀 Key Technical Achievements

- **84.98% SOTA Emotion Accuracy**: Custom ConvNeXt-Tiny engine trained on FER+ dataset.
- **216x Real-time Factor STT**: Whisper Large v3 Turbo integrated via Whisper.cpp.
- **Sub-100ms TTS Latency**: Kokoro 82M neural speech synthesis (beats commercial APIs).
- **WebSocket Streaming**: Real-time transcription with chunked audio processing.
- **Advanced Optimizations**: Multi-tier caching, continuous batching, speculative decoding.
- **Enterprise Security**: Argon2, JWT, rate limiting, PII redaction, voice biometrics.

---

## ⚡ Quick Start (3 Commands)

```bash
# 1. Clone and enter directory
git clone https://github.com/yourusername/voiceforge.git
cd voiceforge

# 2. Start with Docker Compose
docker-compose up -d

# 3. Access the web UI
open http://localhost:3000
```

**That's it!** The entire platform is now running locally.

---

## 🎯 5-Minute Tutorial: Transcribe Your First Audio

### Step 1: Access the Web Interface
Open http://localhost:3000 in your browser. You'll see the VoiceForge dashboard.

### Step 2: Upload an Audio File
1. Click **"New Transcription"** on the dashboard
2. Drag and drop an audio file (MP3, WAV, M4A supported)
3. Select language (auto-detect available)
4. Toggle options:
   - ☑️ Enable speaker diarization (identify multiple speakers)
   - ☑️ Enable PII redaction (remove sensitive info)
   - ☑️ Quality mode (slower but more accurate)

### Step 3: Process
Click **"Start Transcription"**. Processing happens locally:
- 10-minute audio → ~30 seconds processing time
- 1-hour audio → ~3 minutes processing time

### Step 4: Review Results
View the transcript with:
- Word-level timestamps
- Speaker labels (SPEAKER_1, SPEAKER_2)
- Confidence scores
- AI-generated summary
- Sentiment analysis

### Step 5: Export
Download in multiple formats:
- **TXT** - Clean text
- **SRT** - Subtitles for video
- **VTT** - Web video text tracks
- **PDF** - Formatted document

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     VoiceForge v1.0                           │
├─────────────────────────────────────────────────────────────┤
│  Frontend (React)          Backend (FastAPI)        Workers   │
│  Port: 3000                Port: 8000             (Huey)    │
│  ├─ Dashboard              ├─ STT Service                   │
│  ├─ Transcription          ├─ TTS Service                   │
│  ├─ History                ├─ NLP Service                     │
│  ├─ Settings               ├─ Security Service              │
│  └─ Jarvis Agent           └─ Export Service                 │
├─────────────────────────────────────────────────────────────┤
│  Data Layer                                                 │
│  ├─ PostgreSQL + pgvector (vector search)                   │
│  ├─ Valkey/Redis (caching + queues)                         │
│  └─ Local file storage (/uploads, /exports)                  │
├─────────────────────────────────────────────────────────────┤
│  AI Models (All Local - Zero API Costs)                     │
│  ├─ STT: Whisper Large v3 Turbo (216x RTF)                   │
│  ├─ TTS: Kokoro 82M (<100ms TTFB)                            │
│  ├─ Emotion: ConvNeXt FER+ (84.98% accuracy)                │
│  ├─ NLP: TextBlob + Sumy (sentiment, summary)               │
│  └─ Audio: Demucs (source separation)                       │
└─────────────────────────────────────────────────────────────┘
```

---

## 📊 Feature Highlights

| Feature | Status | Performance |
|---------|--------|-------------|
| **Speech-to-Text** | ✅ Production | 216x RTF, 50+ languages |
| **Text-to-Speech** | ✅ Production | 300+ voices, <100ms TTFB |
| **Speaker Diarization** | ✅ Production | Multi-speaker detection |
| **Emotion Recognition** | ✅ Production | 84.98% FER+ accuracy |
| **Voice Biometrics** | ✅ Production | ECAPA-TDNN verification |
| **Audio Enhancement** | ✅ Production | Demucs source separation |
| **PII Redaction** | ✅ Production | Presidio integration |
| **Real-time Streaming** | ✅ Production | WebSocket support |
| **Mobile App** | ✅ Beta | Flutter (iOS/Android) |

---

## 📚 Documentation

| Document | Purpose | Diátaxis Quadrant |
|----------|---------|-------------------|
| [README.md](./README.md) | You are here | Tutorial |
| [ARCHITECTURE.md](./ARCHITECTURE.md) | System design | Explanation |
| [API_REFERENCE.md](./API_REFERENCE.md) | API documentation | Reference |
| [DEPLOYMENT.md](./DEPLOYMENT.md) | Installation guide | How-To |
| [DEVELOPMENT.md](./DEVELOPMENT.md) | Contributing guide | How-To |
| [TESTING.md](./TESTING.md) | Testing & QA | How-To + Reference |
| [SECURITY.md](./SECURITY.md) | Security hardening | Reference |
| [CHANGELOG.md](./CHANGELOG.md) | Version history | Reference |

---

## 🔧 Technology Stack

**Backend:**
- Python 3.10+
- FastAPI (async web framework)
- SQLAlchemy + PostgreSQL
- Huey (task queues)
- Valkey/Redis (caching)

**Frontend:**
- React 18 (TypeScript)
- Tailwind CSS
- React Query (data fetching)
- Recharts (visualization)

**AI/ML:**
- Faster-Whisper (STT)
- Kokoro (TTS)
- PyTorch (deep learning)
- Transformers (Hugging Face)

**Infrastructure:**
- Docker + Docker Compose
- Prometheus + Grafana (monitoring)
- Jaeger (distributed tracing)
- GitHub Actions (CI/CD)

---

## 🌐 Deployment Options

### Option 1: Local Development (Recommended for First-Time)
```bash
docker-compose up -d
```
Access: http://localhost:3000

### Option 2: Free Cloud Deployment
- **Oracle Cloud Free Tier** (ARM64, 24GB RAM)
- **Hugging Face Spaces** (free hosting)
- **Render.com** (free tier available)
- **Google Cloud Run** (pay-per-use)

See [DEPLOYMENT.md](./DEPLOYMENT.md) for detailed guides.

---

## 📈 Performance Benchmarks

| Metric | VoiceForge | Cloud APIs | Savings |
|--------|-----------|------------|---------|
| **STT Cost** | $0 | $0.024/min | 100% |
| **TTS Cost** | $0 | $0.016/min | 100% |
| **Emotion Cost** | $0 | $0.05/call | 100% |
| **1 Hour Audio** | $0 | $2.40 | $2.40 saved |
| **100 Hours** | $0 | $240 | $240 saved |

---

## 🤝 Contributing

We welcome contributions! See [DEVELOPMENT.md](./DEVELOPMENT.md) for:
- Setup instructions
- Coding standards
- Testing requirements
- PR process

---

## 📝 License

MIT License - See [LICENSE](LICENSE) for details.

---

## 🆘 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/voiceforge/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/voiceforge/discussions)
- **Documentation**: [Full Docs](./INDEX.md)

---

**Made with ❤️ by the VoiceForge Team**

*Last Updated: February 2026 | Version 1.0.0*
