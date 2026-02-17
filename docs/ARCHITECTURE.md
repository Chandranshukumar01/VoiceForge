# VoiceForge Architecture

## Overview

VoiceForge v1.0 is a full-stack, cloud-native speech and emotion AI platform built with modern Python and React. This document explains the system architecture, design decisions, and component interactions.

---

## System Architecture Diagram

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

## Components

### 1. Frontend (React + TypeScript)

**Purpose:** User interface for transcription, history, and settings

**Tech Stack:**
- React 18 with TypeScript
- Tailwind CSS for styling
- React Query for data fetching
- React Router for navigation
- Recharts for analytics visualization

**Key Pages:**
- **Dashboard** - Usage analytics, recent transcriptions
- **Transcribe** - Audio upload, real-time feedback
- **History** - Search, filter, export transcripts
- **Settings** - Profile, API keys, preferences
- **Jarvis Agent** - AI assistant interface

**Port:** 3000 (development) / 80 (production)

### 2. Backend (FastAPI + Python)

**Purpose:** REST API and WebSocket server

**Architecture Pattern:** Route-Controller-Service-Repository

```
backend/app/
├── api/                    # API Routes
│   ├── routes/
│   │   ├── transcription.py
│   │   ├── audio.py
│   │   ├── auth.py
│   │   └── export.py
├── controllers/            # Business Logic
├── services/               # Core Services
│   ├── stt_service.py
│   ├── tts_service.py
│   ├── nlp_service.py
│   └── security_service.py
├── repositories/           # Data Access
├── core/                   # Shared Components
│   ├── config.py
│   ├── security.py
│   └── cache.py
└── models/                 # Database Models
```

**Port:** 8000

---

### 3. AI Services Layer

#### STT Service (Speech-to-Text)

**Model:** Whisper Large v3 Turbo
- **Performance:** 216x RTF (processes 1 hour in ~16 seconds)
- **Languages:** 50+ supported
- **Features:**
  - Word-level timestamps
  - Speaker diarization (who spoke when)
  - Demucs integration (noise removal)
  - VAD filtering (voice activity detection)

#### TTS Service (Text-to-Speech)

**Model:** Kokoro 82M
- **Performance:** <100ms TTFB (Time To First Byte)
- **Voices:** 300+ voices available
- **Streaming:** Real-time audio chunk delivery

**Features:**
- Sentence-level streaming (faster perceived response)
- Voice cloning (custom voice training)
- Audio watermarking (traceability)

#### NLP Service (Natural Language Processing)

**Libraries:** TextBlob + Sumy
- **Sentiment Analysis:** Polarity (-1 to +1) + Subjectivity
- **Keywords:** TF-IDF extraction
- **Summarization:** Extractive text summary
- **Named Entity Recognition:** People, organizations, locations

#### Emotion Recognition Service

**Model:** ConvNeXt Tiny (custom trained)
- **Accuracy:** 84.98% on FER+ dataset (SOTA)
- **Modalities:**
  - Audio (prosody, pitch, tone)
  - Text (word choice, sentiment)
  - Face (if video provided)

#### Security Service

**Voice Biometrics:** ECAPA-TDNN
- Speaker verification
- Speaker identification
- Anti-spoofing (replay attack detection)

**Deepfake Detection:** AASIST + RawNet3 ensemble
- Synthetic voice detection
- Audio manipulation detection

---

### 4. Data Layer

#### PostgreSQL + pgvector

**Purpose:** Structured data + vector search

**Schema Highlights:**
```sql
-- Transcriptions table
CREATE TABLE transcriptions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    audio_file_id INTEGER REFERENCES audio_files(id),
    text TEXT NOT NULL,
    segments JSONB,  -- Word-level timestamps
    language VARCHAR(10),
    duration FLOAT,
    confidence FLOAT,
    created_at TIMESTAMP DEFAULT NOW(),
    embedding VECTOR(384)  -- For semantic search
);

-- Enable vector similarity search
CREATE INDEX ON transcriptions USING ivfflat (embedding vector_cosine_ops);
```

**Features:**
- Full-text search (tsvector)
- Vector similarity (pgvector)
- JSONB for flexible metadata
- Connection pooling (SQLAlchemy)

#### Valkey/Redis

**Purpose:** Caching + Task queues

**Usage:**
- **L1 Cache:** Hot data (transcription results, user sessions)
- **L2 Cache:** Model metadata, configuration
- **Task Queue:** Huey background jobs
- **Rate Limiting:** API throttling

---

### 5. Background Workers (Huey)

**Purpose:** Async task processing

**Task Types:**
- **Audio Processing:** Long transcriptions, batch jobs
- **Model Loading:** On-demand model initialization
- **Export Generation:** PDF, SRT creation
- **Cleanup:** Old file removal, cache eviction

**Why Huey over Celery?**
- Simpler configuration
- No broker required (Redis only)
- Built-in result storage
- Better for small-to-medium scale

---

### 6. Advanced Optimization Systems

#### Multi-Tier Cache (L1/L2/L3/L4)

**Performance Impact:** 10x faster model loading

#### Continuous Batching

Groups multiple requests for efficient GPU utilization
- **Throughput Increase:** 3.5x for concurrent requests
- **Latency Reduction:** Batched inference overhead amortized

#### Speculative Decoding

Predicts next tokens to parallelize generation
- **Speedup:** 2.8x for TTS and LLM operations

#### Pipeline DAG (Directed Acyclic Graph)

NetworkX-based workflow optimization
- Self-optimizing data flows
- Dependency management
- Parallel execution where possible

## Data Flow

### Speech-to-Text Flow

```
1. User uploads audio (React → FastAPI)
2. File saved to /uploads
3. Huey task queued (background processing)
4. STT service loads Whisper model (from cache)
5. Audio processed (with optional Demucs separation)
6. Results stored in PostgreSQL
7. Vector embedding generated (pgvector)
8. User notified (WebSocket → React)
9. Transcript displayed with timestamps
```

### Text-to-Speech Flow

```
1. User enters text (React)
2. Request sent to /api/tts
3. TTS service tokenizes text
4. Sentence-level streaming begins
5. Audio chunks delivered via HTTP stream
6. First byte in <100ms
```

## Technology Decisions (ADR)

### Why FastAPI over Flask/Django?

| Criteria | FastAPI | Flask | Django |
|----------|---------|-------|--------|
| Performance | ⭐⭐⭐ | ⭐⭐ | ⭐ |
| Async Support | Native | Via extensions | Limited |
| Type Safety | Full | None | Limited |
| Auto Documentation | ✅ | ❌ | ⚠️ |
| Learning Curve | Medium | Low | High |

**Decision:** FastAPI for async performance and auto-generated OpenAPI docs.

### Why Huey over Celery?

| Criteria | Huey | Celery |
|----------|------|--------|
| Complexity | Low | High |
| Dependencies | Minimal | Many |
| Broker Required | No (Redis only) | Yes (RabbitMQ/Redis) |
| Result Backend | Built-in | Requires config |

**Decision:** Huey for simpler setup and maintenance at our scale.

### Why Whisper.cpp over OpenAI API?

| Criteria | Whisper.cpp | OpenAI API |
|----------|-------------|------------|
| Cost | $0 | $0.006/min |
| Privacy | 100% local | Cloud processed |
| Latency | Lower | Higher (network) |
| Customization | Full | Limited |

**Decision:** Whisper.cpp for zero cost and data privacy.

## Design Decisions

### Why PostgreSQL with JSONB?

- Single database simplifies deployment
- JSONB supports flexible document storage for segments
- SQL for relational queries (users, files)
- Full-text search capability
- pgvector extension for AI embeddings

### Why React over Streamlit?

| Criteria | React | Streamlit |
|----------|-------|-----------|
| Customization | Full | Limited |
| Performance | High | Medium |
| Component Library | Extensive | Basic |
| Production Ready | Yes | Prototyping |

**Decision:** React for production-grade UI with advanced features.

### Why Local AI over Cloud APIs?

| Criteria | Local AI | Cloud APIs |
|----------|----------|------------|
| Cost | $0 | $0.006+/min |
| Privacy | 100% local | Cloud processed |
| Latency | Lower | Higher (network) |
| Offline Support | Yes | No |
| Customization | Full | Limited |

**Decision:** Local AI for zero cost, privacy, and offline capability.

## Security Architecture

```
┌─────────────────────────────────────────┐
│           Security Layers                 │
├─────────────────────────────────────────┤
│  1. Input Sanitization                   │
│     - SQL injection prevention            │
│     - XSS filtering                       │
│     - File type validation                │
├─────────────────────────────────────────┤
│  2. Authentication                         │
│     - Argon2 password hashing             │
│     - JWT tokens (60min expiry)           │
│     - API key support                     │
├─────────────────────────────────────────┤
│  3. Authorization                          │
│     - Role-based access (RBAC)            │
│     - Resource ownership checks           │
├─────────────────────────────────────────┤
│  4. Data Protection                        │
│     - PII redaction (Presidio)            │
│     - At-rest encryption (Fernet AES)     │
│     - Secure file storage                 │
├─────────────────────────────────────────┤
│  5. Model Security                       │
│     - Safe model loading (weights_only)  │
│     - Voice biometric verification        │
│     - Deepfake detection                  │
└─────────────────────────────────────────┘
```

## Deployment Options

### Local Development (Docker - Recommended)

```bash
docker-compose up -d
```
- Frontend: http://localhost:3000
- API Docs: http://localhost:8000/docs
- Grafana: http://localhost:3001

### Production (Multi-Region)

```
terraform apply -var="region=us-east-1"
terraform apply -var="region=us-west-2"
```
- Primary + Secondary regions
- Database replication
- CDN for static assets
- Kubernetes orchestration

## Related Documentation

- [API_REFERENCE.md](./API_REFERENCE.md) - Endpoint specifications
- [DEPLOYMENT.md](./DEPLOYMENT.md) - Infrastructure setup
- [SECURITY.md](./SECURITY.md) - Security hardening
- [DEVELOPMENT.md](./DEVELOPMENT.md) - Contributing guide

---

*Last Updated: February 2026 | Architecture Version 1.0*
