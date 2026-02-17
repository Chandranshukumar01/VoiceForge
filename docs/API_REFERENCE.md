# VoiceForge API Reference

Complete API documentation for VoiceForge v4.0.

---

## Base URL

- **Development:** `http://localhost:8000`
- **Production:** `https://api.voiceforge.example.com`

---

## Authentication

Most endpoints require authentication via JWT Bearer token.

```http
Authorization: Bearer <token>
```

### Getting a Token

**POST** `/api/v1/auth/login`

**Request (Form Data):**
```
username: user@example.com
password: strongpassword123
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

---

## Core Endpoints

### Health Check

#### GET /health

Check if the API is running.

**Response:**
```json
{
  "status": "healthy",
  "service": "voiceforge-api",
  "version": "4.0.0",
  "timestamp": "2026-02-13T10:30:00Z"
}
```

#### GET /health/memory

Get current memory usage and loaded models.

**Response:**
```json
{
  "memory_mb": 1523.4,
  "loaded_models": ["whisper-large-v3", "kokoro-82m"],
  "models_detail": {
    "whisper-large-v3": {
      "loaded": true,
      "idle_seconds": 45.2,
      "memory_mb": 1200
    }
  },
  "cache_stats": {
    "hits": 1234,
    "misses": 56,
    "hit_rate": 0.956
  }
}
```

#### POST /health/memory/cleanup

Unload idle models to free memory.

**Response:**
```json
{
  "unloaded_models": ["whisper-large-v3"],
  "memory_freed_mb": 1200,
  "current_memory_mb": 323.4
}
```

---

### Authentication

#### POST /api/v1/auth/register

Register a new user.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "strongpassword123",
  "name": "Jane Doe"
}
```

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "name": "Jane Doe",
  "created_at": "2024-01-01T10:00:00Z"
}
```

#### POST /api/v1/auth/login

Login to get a JWT token.

**Request (Form Data):**
```
username: user@example.com
password: strongpassword123
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

#### GET /api/v1/auth/me

Get current user profile.

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "name": "Jane Doe",
  "created_at": "2024-01-01T10:00:00Z",
  "api_key": "vf_live_abc123xyz",
  "usage_stats": {
    "transcriptions_this_month": 45,
    "minutes_processed": 180
  }
}
```

---

### Speech-to-Text (STT)

#### POST /api/v1/stt/upload

Upload and transcribe an audio file.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `file`: Audio file (MP3, WAV, M4A, OGG, FLAC, max 500MB)
  - `language`: Optional language code (e.g., "en-US", "es-ES")
  - `enable_diarization`: Boolean, enable speaker identification
  - `enable_pii_redaction`: Boolean, remove sensitive information
  - `quality_mode`: Boolean, slower but more accurate
  - `isolate_vocals`: Boolean, separate vocals from background

**Response:**
```json
{
  "id": 123,
  "text": "Hello world, this is a test transcription...",
  "language": "en",
  "confidence": 0.95,
  "duration": 45.5,
  "processing_time": 3.2,
  "rtfx": 14.2,
  "segments": [
    {
      "start_time": 0.0,
      "end_time": 3.5,
      "text": "Hello world",
      "speaker": "SPEAKER_1",
      "confidence": 0.98,
      "words": [
        {"word": "Hello", "start": 0.0, "end": 0.8, "confidence": 0.99},
        {"word": "world", "start": 0.9, "end": 1.5, "confidence": 0.97}
      ]
    }
  ],
  "sentiment": {
    "polarity": 0.2,
    "subjectivity": 0.3,
    "overall": "positive"
  },
  "keywords": ["hello", "world", "test"],
  "summary": "A short test recording demonstrating the transcription service."
}
```

#### POST /api/v1/stt/batch

Process multiple audio files in batch.

**Request:**
```json
{
  "file_ids": [1, 2, 3],
  "language": "en",
  "enable_diarization": true
}
```

**Response:**
```json
{
  "batch_id": "batch_abc123",
  "status": "processing",
  "total_files": 3,
  "completed": 0,
  "estimated_completion": "2026-02-13T11:00:00Z"
}
```

#### GET /api/v1/stt/{transcription_id}

Get a specific transcription by ID.

**Response:** Same as upload response.

#### DELETE /api/v1/stt/{transcription_id}

Delete a transcription.

**Response:**
```json
{
  "success": true,
  "message": "Transcription deleted"
}
```

---

### Text-to-Speech (TTS)

#### GET /api/v1/tts/voices

List all available voices.

**Response:**
```json
{
  "voices": [
    {
      "id": "af_bella",
      "name": "Bella",
      "language": "en-US",
      "gender": "female",
      "preview_url": "/api/v1/tts/preview/af_bella",
      "traits": ["warm", "professional"]
    },
    {
      "id": "am_adam",
      "name": "Adam",
      "language": "en-US",
      "gender": "male",
      "preview_url": "/api/v1/tts/preview/am_adam",
      "traits": ["clear", "authoritative"]
    }
  ],
  "count": 300
}
```

#### POST /api/v1/tts/synthesize

Generate speech from text.

**Request:**
```json
{
  "text": "Hello, this is a test of the text to speech system.",
  "voice_id": "af_bella",
  "speed": 1.0,
  "format": "mp3"
}
```

**Response:**
- **Content-Type:** `audio/mpeg`
- **Body:** Audio file bytes

#### POST /api/v1/tts/synthesize/stream

Stream audio in real-time (sentence-by-sentence).

**Request:**
```json
{
  "text": "This is a long text that will be streamed sentence by sentence.",
  "voice_id": "af_bella"
}
```

**Response:**
- **Content-Type:** `audio/mpeg` (chunked)
- TTFB: <100ms

#### POST /api/v1/tts/clone

Clone a voice from sample audio.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `audio_sample`: 10-30 second voice sample
  - `voice_name": "My Custom Voice"

**Response:**
```json
{
  "voice_id": "custom_voice_abc123",
  "name": "My Custom Voice",
  "status": "ready",
  "preview_url": "/api/v1/tts/preview/custom_voice_abc123"
}
```

---

### Audio Processing

#### POST /api/v1/audio/separate

Separate audio sources (vocals, drums, bass, other).

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `file`: Audio file (MP3, WAV)
  - `stems`: ["vocals", "drums", "bass", "other"]

**Response:**
```json
{
  "job_id": "sep_abc123",
  "status": "processing",
  "estimated_time": 30
}
```

#### GET /api/v1/audio/separate/{job_id}

Get separation results.

**Response:**
```json
{
  "job_id": "sep_abc123",
  "status": "completed",
  "stems": {
    "vocals": "/uploads/separated/vocals.mp3",
    "drums": "/uploads/separated/drums.mp3",
    "bass": "/uploads/separated/bass.mp3",
    "other": "/uploads/separated/other.mp3"
  }
}
```

#### POST /api/v1/audio/enhance

Enhance audio quality (super-resolution).

**Request:**
```json
{
  "file_id": 123,
  "target_sample_rate": 48000,
  "noise_reduction": true
}
```

**Response:**
```json
{
  "job_id": "enh_abc123",
  "status": "processing",
  "original_quality": "16kHz",
  "target_quality": "48kHz"
}
```

---

### Transcript Management

#### GET /api/v1/transcripts

List all transcripts with pagination.

**Query Parameters:**
- `page`: Page number (default: 1)
- `limit`: Items per page (default: 20, max: 100)
- `search`: Search text
- `language`: Filter by language
- `date_from`: Start date (ISO 8601)
- `date_to`: End date (ISO 8601)

**Response:**
```json
{
  "items": [
    {
      "id": 123,
      "text_preview": "Hello world...",
      "language": "en",
      "duration": 45.5,
      "created_at": "2024-01-15T10:30:00Z"
    }
  ],
  "total": 150,
  "page": 1,
  "pages": 8
}
```

#### GET /api/v1/transcripts/{id}/export

Export transcript in various formats.

**Query Parameters:**
- `format`: txt, srt, vtt, pdf, json

**Response:** File download

#### POST /api/v1/transcripts/{id}/share

Create a shareable link.

**Request:**
```json
{
  "expires_in_days": 7,
  "password": "optional_password"
}
```

**Response:**
```json
{
  "share_url": "https://voiceforge.io/s/abc123",
  "expires_at": "2024-01-22T10:30:00Z"
}
```

---

### WebSocket Real-Time Streaming

#### WebSocket /ws/transcribe

Real-time transcription streaming.

**Connection:**
```javascript
const ws = new WebSocket('ws://localhost:8000/ws/transcribe?client_id=my_client');
```

**Start Transcription:**
```json
{
  "type": "start",
  "config": {
    "language": "en-US",
    "model": "whisper-tiny",
    "enable_diarization": false
  }
}
```

**Send Audio Chunk:**
```json
{
  "type": "audio",
  "data": "base64_encoded_audio_chunk"
}
```

**Partial Result:**
```json
{
  "type": "partial",
  "text": "Hello world",
  "confidence": 0.95,
  "timestamp": "2026-02-13T10:30:00Z",
  "is_final": false
}
```

**Final Result:**
```json
{
  "type": "final",
  "text": "Hello world, this is a complete sentence.",
  "duration": 3.5,
  "word_count": 7,
  "timestamp": "2026-02-13T10:30:05Z"
}
```

**Stop:**
```json
{
  "type": "stop"
}
```

---

### AI Analysis

#### POST /api/v1/analyze/sentiment

Analyze sentiment of text.

**Request:**
```json
{
  "text": "This product is absolutely amazing! I love it."
}
```

**Response:**
```json
{
  "polarity": 0.8,
  "subjectivity": 0.9,
  "overall": "positive",
  "confidence": 0.95
}
```

#### POST /api/v1/analyze/keywords

Extract keywords from text.

**Request:**
```json
{
  "text": "Machine learning is transforming how we build software applications.",
  "count": 5
}
```

**Response:**
```json
{
  "keywords": [
    {"word": "machine learning", "score": 0.95},
    {"word": "software", "score": 0.82},
    {"word": "applications", "score": 0.78},
    {"word": "transforming", "score": 0.71},
    {"word": "build", "score": 0.65}
  ]
}
```

#### POST /api/v1/analyze/summarize

Generate a summary of text.

**Request:**
```json
{
  "text": "Long text here...",
  "ratio": 0.2,
  "method": "extractive"
}
```

**Response:**
```json
{
  "summary": "Key points from the text...",
  "original_length": 5000,
  "summary_length": 150,
  "compression_ratio": 0.03
}
```

#### POST /api/v1/analyze/emotion

Detect emotions in audio/text.

**Request:**
```json
{
  "transcription_id": 123,
  "modality": "audio"  // or "text", "multimodal"
}
```

**Response:**
```json
{
  "emotions": {
    "happy": 0.65,
    "neutral": 0.25,
    "sad": 0.08,
    "angry": 0.02
  },
  "dominant": "happy",
  "confidence": 0.92
}
```

---

### Security & Biometrics

#### POST /api/v1/security/voice/enroll

Enroll voice for biometric verification.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `voice_samples[]`: 3-5 voice samples (5-10 seconds each)

**Response:**
```json
{
  "enrollment_id": "env_abc123",
  "status": "active",
  "voiceprint_created": true
}
```

#### POST /api/v1/security/voice/verify

Verify voice against enrolled voiceprint.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `voice_sample`: Voice sample to verify
  - `enrollment_id": "env_abc123"

**Response:**
```json
{
  "match": true,
  "confidence": 0.94,
  "score": 0.87,
  "threshold": 0.75
}
```

#### POST /api/v1/security/deepfake/detect

Detect synthetic or manipulated audio.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `audio`: Audio file to analyze

**Response:**
```json
{
  "is_fake": false,
  "confidence": 0.98,
  "model_scores": {
    "aasist": 0.02,
    "rawnet3": 0.01
  },
  "indicators": []
}
```

---

## Error Handling

### Error Response Format

All errors follow this format:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid request parameters",
    "details": {
      "field": "language",
      "issue": "Unsupported language code"
    },
    "timestamp": "2026-02-13T10:30:00Z",
    "request_id": "req_abc123"
  }
}
```

### Common Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `AUTHENTICATION_ERROR` | 401 | Invalid or missing token |
| `AUTHORIZATION_ERROR` | 403 | Insufficient permissions |
| `NOT_FOUND` | 404 | Resource doesn't exist |
| `VALIDATION_ERROR` | 422 | Invalid request data |
| `RATE_LIMIT_EXCEEDED` | 429 | Too many requests |
| `INTERNAL_ERROR` | 500 | Server error |
| `SERVICE_UNAVAILABLE` | 503 | Service temporarily down |

---

## Rate Limiting

Rate limits are applied per API key:

| Endpoint Type | Limit | Window |
|--------------|-------|--------|
| Authentication | 5 | per minute |
| STT Upload | 10 | per minute |
| TTS Synthesis | 30 | per minute |
| Analysis | 60 | per minute |
| All Others | 100 | per minute |

**Rate Limit Headers:**
```http
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1707820800
```

---

## SDK Examples

### Python

```python
import requests

# Upload and transcribe
url = "http://localhost:8000/api/v1/stt/upload"
headers = {"Authorization": "Bearer YOUR_TOKEN"}
files = {"file": open("audio.mp3", "rb")}
data = {"language": "en", "enable_diarization": True}

response = requests.post(url, headers=headers, files=files, data=data)
transcript = response.json()
print(f"Text: {transcript['text']}")
```

### JavaScript

```javascript
// WebSocket streaming
const ws = new WebSocket('ws://localhost:8000/ws/transcribe');

ws.onopen = () => {
  ws.send(JSON.stringify({
    type: 'start',
    config: { language: 'en-US' }
  }));
};

ws.onmessage = (event) => {
  const result = JSON.parse(event.data);
  console.log(result.text);
};
```

### cURL

```bash
# Upload audio
curl -X POST http://localhost:8000/api/v1/stt/upload \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@audio.mp3" \
  -F "language=en"
```

---

## OpenAPI Specification

Interactive API documentation is available at:

**Development:** http://localhost:8000/docs  
**Production:** https://api.voiceforge.example.com/docs

---

*Last Updated: February 2026 | API Version 4.0*

# VoiceForge API Reference

Complete API documentation for VoiceForge v4.0.

---

## Base URL

- **Development:** `http://localhost:8000`
- **Production:** `https://api.voiceforge.example.com`

---

## Authentication

Most endpoints require authentication via JWT Bearer token.

```http
Authorization: Bearer <token>
```

### Getting a Token

**POST** `/api/v1/auth/login`

**Request (Form Data):**
```
username: user@example.com
password: strongpassword123
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

---

## Core Endpoints

### Health Check

#### GET /health

Check if the API is running.

**Response:**
```json
{
  "status": "healthy",
  "service": "voiceforge-api",
  "version": "4.0.0",
  "timestamp": "2026-02-13T10:30:00Z"
}
```

#### GET /health/memory

Get current memory usage and loaded models.

**Response:**
```json
{
  "memory_mb": 1523.4,
  "loaded_models": ["whisper-large-v3", "kokoro-82m"],
  "models_detail": {
    "whisper-large-v3": {
      "loaded": true,
      "idle_seconds": 45.2,
      "memory_mb": 1200
    }
  },
  "cache_stats": {
    "hits": 1234,
    "misses": 56,
    "hit_rate": 0.956
  }
}
```

#### POST /health/memory/cleanup

Unload idle models to free memory.

**Response:**
```json
{
  "unloaded_models": ["whisper-large-v3"],
  "memory_freed_mb": 1200,
  "current_memory_mb": 323.4
}
```

---

### Authentication

#### POST /api/v1/auth/register

Register a new user.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "strongpassword123",
  "name": "Jane Doe"
}
```

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "name": "Jane Doe",
  "created_at": "2024-01-01T10:00:00Z"
}
```

#### POST /api/v1/auth/login

Login to get a JWT token.

**Request (Form Data):**
```
username: user@example.com
password: strongpassword123
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

#### GET /api/v1/auth/me

Get current user profile.

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "name": "Jane Doe",
  "created_at": "2024-01-01T10:00:00Z",
  "api_key": "vf_live_abc123xyz",
  "usage_stats": {
    "transcriptions_this_month": 45,
    "minutes_processed": 180
  }
}
```

---

### Speech-to-Text (STT)

#### POST /api/v1/stt/upload

Upload and transcribe an audio file.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `file`: Audio file (MP3, WAV, M4A, OGG, FLAC, max 500MB)
  - `language`: Optional language code (e.g., "en-US", "es-ES")
  - `enable_diarization`: Boolean, enable speaker identification
  - `enable_pii_redaction`: Boolean, remove sensitive information
  - `quality_mode`: Boolean, slower but more accurate
  - `isolate_vocals`: Boolean, separate vocals from background

**Response:**
```json
{
  "id": 123,
  "text": "Hello world, this is a test transcription...",
  "language": "en",
  "confidence": 0.95,
  "duration": 45.5,
  "processing_time": 3.2,
  "rtfx": 14.2,
  "segments": [
    {
      "start_time": 0.0,
      "end_time": 3.5,
      "text": "Hello world",
      "speaker": "SPEAKER_1",
      "confidence": 0.98,
      "words": [
        {"word": "Hello", "start": 0.0, "end": 0.8, "confidence": 0.99},
        {"word": "world", "start": 0.9, "end": 1.5, "confidence": 0.97}
      ]
    }
  ],
  "sentiment": {
    "polarity": 0.2,
    "subjectivity": 0.3,
    "overall": "positive"
  },
  "keywords": ["hello", "world", "test"],
  "summary": "A short test recording demonstrating the transcription service."
}
```

#### POST /api/v1/stt/batch

Process multiple audio files in batch.

**Request:**
```json
{
  "file_ids": [1, 2, 3],
  "language": "en",
  "enable_diarization": true
}
```

**Response:**
```json
{
  "batch_id": "batch_abc123",
  "status": "processing",
  "total_files": 3,
  "completed": 0,
  "estimated_completion": "2026-02-13T11:00:00Z"
}
```

#### GET /api/v1/stt/{transcription_id}

Get a specific transcription by ID.

**Response:** Same as upload response.

#### DELETE /api/v1/stt/{transcription_id}

Delete a transcription.

**Response:**
```json
{
  "success": true,
  "message": "Transcription deleted"
}
```

---

### Text-to-Speech (TTS)

#### GET /api/v1/tts/voices

List all available voices.

**Response:**
```json
{
  "voices": [
    {
      "id": "af_bella",
      "name": "Bella",
      "language": "en-US",
      "gender": "female",
      "preview_url": "/api/v1/tts/preview/af_bella",
      "traits": ["warm", "professional"]
    },
    {
      "id": "am_adam",
      "name": "Adam",
      "language": "en-US",
      "gender": "male",
      "preview_url": "/api/v1/tts/preview/am_adam",
      "traits": ["clear", "authoritative"]
    }
  ],
  "count": 300
}
```

#### POST /api/v1/tts/synthesize

Generate speech from text.

**Request:**
```json
{
  "text": "Hello, this is a test of the text to speech system.",
  "voice_id": "af_bella",
  "speed": 1.0,
  "format": "mp3"
}
```

**Response:**
- **Content-Type:** `audio/mpeg`
- **Body:** Audio file bytes

#### POST /api/v1/tts/synthesize/stream

Stream audio in real-time (sentence-by-sentence).

**Request:**
```json
{
  "text": "This is a long text that will be streamed sentence by sentence.",
  "voice_id": "af_bella"
}
```

**Response:**
- **Content-Type:** `audio/mpeg` (chunked)
- TTFB: <100ms

#### POST /api/v1/tts/clone

Clone a voice from sample audio.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `audio_sample`: 10-30 second voice sample
  - `voice_name": "My Custom Voice"

**Response:**
```json
{
  "voice_id": "custom_voice_abc123",
  "name": "My Custom Voice",
  "status": "ready",
  "preview_url": "/api/v1/tts/preview/custom_voice_abc123"
}
```

---

### Audio Processing

#### POST /api/v1/audio/separate

Separate audio sources (vocals, drums, bass, other).

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `file`: Audio file (MP3, WAV)
  - `stems`: ["vocals", "drums", "bass", "other"]

**Response:**
```json
{
  "job_id": "sep_abc123",
  "status": "processing",
  "estimated_time": 30
}
```

#### GET /api/v1/audio/separate/{job_id}

Get separation results.

**Response:**
```json
{
  "job_id": "sep_abc123",
  "status": "completed",
  "stems": {
    "vocals": "/uploads/separated/vocals.mp3",
    "drums": "/uploads/separated/drums.mp3",
    "bass": "/uploads/separated/bass.mp3",
    "other": "/uploads/separated/other.mp3"
  }
}
```

#### POST /api/v1/audio/enhance

Enhance audio quality (super-resolution).

**Request:**
```json
{
  "file_id": 123,
  "target_sample_rate": 48000,
  "noise_reduction": true
}
```

**Response:**
```json
{
  "job_id": "enh_abc123",
  "status": "processing",
  "original_quality": "16kHz",
  "target_quality": "48kHz"
}
```

---

### Transcript Management

#### GET /api/v1/transcripts

List all transcripts with pagination.

**Query Parameters:**
- `page`: Page number (default: 1)
- `limit`: Items per page (default: 20, max: 100)
- `search`: Search text
- `language`: Filter by language
- `date_from`: Start date (ISO 8601)
- `date_to`: End date (ISO 8601)

**Response:**
```json
{
  "items": [
    {
      "id": 123,
      "text_preview": "Hello world...",
      "language": "en",
      "duration": 45.5,
      "created_at": "2024-01-15T10:30:00Z"
    }
  ],
  "total": 150,
  "page": 1,
  "pages": 8
}
```

#### GET /api/v1/transcripts/{id}/export

Export transcript in various formats.

**Query Parameters:**
- `format`: txt, srt, vtt, pdf, json

**Response:** File download

#### POST /api/v1/transcripts/{id}/share

Create a shareable link.

**Request:**
```json
{
  "expires_in_days": 7,
  "password": "optional_password"
}
```

**Response:**
```json
{
  "share_url": "https://voiceforge.io/s/abc123",
  "expires_at": "2024-01-22T10:30:00Z"
}
```

---

### WebSocket Real-Time Streaming

#### WebSocket /ws/transcribe

Real-time transcription streaming.

**Connection:**
```javascript
const ws = new WebSocket('ws://localhost:8000/ws/transcribe?client_id=my_client');
```

**Start Transcription:**
```json
{
  "type": "start",
  "config": {
    "language": "en-US",
    "model": "whisper-tiny",
    "enable_diarization": false
  }
}
```

**Send Audio Chunk:**
```json
{
  "type": "audio",
  "data": "base64_encoded_audio_chunk"
}
```

**Partial Result:**
```json
{
  "type": "partial",
  "text": "Hello world",
  "confidence": 0.95,
  "timestamp": "2026-02-13T10:30:00Z",
  "is_final": false
}
```

**Final Result:**
```json
{
  "type": "final",
  "text": "Hello world, this is a complete sentence.",
  "duration": 3.5,
  "word_count": 7,
  "timestamp": "2026-02-13T10:30:05Z"
}
```

**Stop:**
```json
{
  "type": "stop"
}
```

---

### AI Analysis

#### POST /api/v1/analyze/sentiment

Analyze sentiment of text.

**Request:**
```json
{
  "text": "This product is absolutely amazing! I love it."
}
```

**Response:**
```json
{
  "polarity": 0.8,
  "subjectivity": 0.9,
  "overall": "positive",
  "confidence": 0.95
}
```

#### POST /api/v1/analyze/keywords

Extract keywords from text.

**Request:**
```json
{
  "text": "Machine learning is transforming how we build software applications.",
  "count": 5
}
```

**Response:**
```json
{
  "keywords": [
    {"word": "machine learning", "score": 0.95},
    {"word": "software", "score": 0.82},
    {"word": "applications", "score": 0.78},
    {"word": "transforming", "score": 0.71},
    {"word": "build", "score": 0.65}
  ]
}
```

#### POST /api/v1/analyze/summarize

Generate a summary of text.

**Request:**
```json
{
  "text": "Long text here...",
  "ratio": 0.2,
  "method": "extractive"
}
```

**Response:**
```json
{
  "summary": "Key points from the text...",
  "original_length": 5000,
  "summary_length": 150,
  "compression_ratio": 0.03
}
```

#### POST /api/v1/analyze/emotion

Detect emotions in audio/text.

**Request:**
```json
{
  "transcription_id": 123,
  "modality": "audio"  // or "text", "multimodal"
}
```

**Response:**
```json
{
  "emotions": {
    "happy": 0.65,
    "neutral": 0.25,
    "sad": 0.08,
    "angry": 0.02
  },
  "dominant": "happy",
  "confidence": 0.92
}
```

---

### Security & Biometrics

#### POST /api/v1/security/voice/enroll

Enroll voice for biometric verification.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `voice_samples[]`: 3-5 voice samples (5-10 seconds each)

**Response:**
```json
{
  "enrollment_id": "env_abc123",
  "status": "active",
  "voiceprint_created": true
}
```

#### POST /api/v1/security/voice/verify

Verify voice against enrolled voiceprint.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `voice_sample`: Voice sample to verify
  - `enrollment_id": "env_abc123"

**Response:**
```json
{
  "match": true,
  "confidence": 0.94,
  "score": 0.87,
  "threshold": 0.75
}
```

#### POST /api/v1/security/deepfake/detect

Detect synthetic or manipulated audio.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `audio`: Audio file to analyze

**Response:**
```json
{
  "is_fake": false,
  "confidence": 0.98,
  "model_scores": {
    "aasist": 0.02,
    "rawnet3": 0.01
  },
  "indicators": []
}
```

---

## Error Handling

### Error Response Format

All errors follow this format:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid request parameters",
    "details": {
      "field": "language",
      "issue": "Unsupported language code"
    },
    "timestamp": "2026-02-13T10:30:00Z",
    "request_id": "req_abc123"
  }
}
```

### Common Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `AUTHENTICATION_ERROR` | 401 | Invalid or missing token |
| `AUTHORIZATION_ERROR` | 403 | Insufficient permissions |
| `NOT_FOUND` | 404 | Resource doesn't exist |
| `VALIDATION_ERROR` | 422 | Invalid request data |
| `RATE_LIMIT_EXCEEDED` | 429 | Too many requests |
| `INTERNAL_ERROR` | 500 | Server error |
| `SERVICE_UNAVAILABLE` | 503 | Service temporarily down |

---

## Rate Limiting

Rate limits are applied per API key:

| Endpoint Type | Limit | Window |
|--------------|-------|--------|
| Authentication | 5 | per minute |
| STT Upload | 10 | per minute |
| TTS Synthesis | 30 | per minute |
| Analysis | 60 | per minute |
| All Others | 100 | per minute |

**Rate Limit Headers:**
```http
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1707820800
```

---

## SDK Examples

### Python

```python
import requests

# Upload and transcribe
url = "http://localhost:8000/api/v1/stt/upload"
headers = {"Authorization": "Bearer YOUR_TOKEN"}
files = {"file": open("audio.mp3", "rb")}
data = {"language": "en", "enable_diarization": True}

response = requests.post(url, headers=headers, files=files, data=data)
transcript = response.json()
print(f"Text: {transcript['text']}")
```

### JavaScript

```javascript
// WebSocket streaming
const ws = new WebSocket('ws://localhost:8000/ws/transcribe');

ws.onopen = () => {
  ws.send(JSON.stringify({
    type: 'start',
    config: { language: 'en-US' }
  }));
};

ws.onmessage = (event) => {
  const result = JSON.parse(event.data);
  console.log(result.text);
};
```

### cURL

```bash
# Upload audio
curl -X POST http://localhost:8000/api/v1/stt/upload \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@audio.mp3" \
  -F "language=en"
```

---

## OpenAPI Specification

Interactive API documentation is available at:

**Development:** http://localhost:8000/docs  
**Production:** https://api.voiceforge.example.com/docs

---

*Last Updated: February 2026 | API Version 4.0*

# VoiceForge API Reference

Complete API documentation for VoiceForge v1.0.

---

## Base URL

- **Development:** `http://localhost:8000`
- **Production:** `https://api.voiceforge.example.com`

---

## Authentication

Most endpoints require authentication via JWT Bearer token.

```http
Authorization: Bearer <token>
```

### Getting a Token

**POST** `/api/v1/auth/login`

**Request (Form Data):**
```
username: user@example.com
password: strongpassword123
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

---

## Core Endpoints

### Health Check

#### GET /health

Check if the API is running.

**Response:**
```json
{
  "status": "healthy",
  "service": "voiceforge-api",
  "version": "4.0.0",
  "timestamp": "2026-02-13T10:30:00Z"
}
```

#### GET /health/memory

Get current memory usage and loaded models.

**Response:**
```json
{
  "memory_mb": 1523.4,
  "loaded_models": ["whisper-large-v3", "kokoro-82m"],
  "models_detail": {
    "whisper-large-v3": {
      "loaded": true,
      "idle_seconds": 45.2,
      "memory_mb": 1200
    }
  },
  "cache_stats": {
    "hits": 1234,
    "misses": 56,
    "hit_rate": 0.956
  }
}
```

#### POST /health/memory/cleanup

Unload idle models to free memory.

**Response:**
```json
{
  "unloaded_models": ["whisper-large-v3"],
  "memory_freed_mb": 1200,
  "current_memory_mb": 323.4
}
```

---

### Authentication

#### POST /api/v1/auth/register

Register a new user.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "strongpassword123",
  "name": "Jane Doe"
}
```

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "name": "Jane Doe",
  "created_at": "2024-01-01T10:00:00Z"
}
```

#### POST /api/v1/auth/login

Login to get a JWT token.

**Request (Form Data):**
```
username: user@example.com
password: strongpassword123
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

#### GET /api/v1/auth/me

Get current user profile.

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "name": "Jane Doe",
  "created_at": "2024-01-01T10:00:00Z",
  "api_key": "vf_live_abc123xyz",
  "usage_stats": {
    "transcriptions_this_month": 45,
    "minutes_processed": 180
  }
}
```

---

### Speech-to-Text (STT)

#### POST /api/v1/stt/upload

Upload and transcribe an audio file.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `file`: Audio file (MP3, WAV, M4A, OGG, FLAC, max 500MB)
  - `language`: Optional language code (e.g., "en-US", "es-ES")
  - `enable_diarization`: Boolean, enable speaker identification
  - `enable_pii_redaction`: Boolean, remove sensitive information
  - `quality_mode`: Boolean, slower but more accurate
  - `isolate_vocals`: Boolean, separate vocals from background

**Response:**
```json
{
  "id": 123,
  "text": "Hello world, this is a test transcription...",
  "language": "en",
  "confidence": 0.95,
  "duration": 45.5,
  "processing_time": 3.2,
  "rtfx": 14.2,
  "segments": [
    {
      "start_time": 0.0,
      "end_time": 3.5,
      "text": "Hello world",
      "speaker": "SPEAKER_1",
      "confidence": 0.98,
      "words": [
        {"word": "Hello", "start": 0.0, "end": 0.8, "confidence": 0.99},
        {"word": "world", "start": 0.9, "end": 1.5, "confidence": 0.97}
      ]
    }
  ],
  "sentiment": {
    "polarity": 0.2,
    "subjectivity": 0.3,
    "overall": "positive"
  },
  "keywords": ["hello", "world", "test"],
  "summary": "A short test recording demonstrating the transcription service."
}
```

#### POST /api/v1/stt/batch

Process multiple audio files in batch.

**Request:**
```json
{
  "file_ids": [1, 2, 3],
  "language": "en",
  "enable_diarization": true
}
```

**Response:**
```json
{
  "batch_id": "batch_abc123",
  "status": "processing",
  "total_files": 3,
  "completed": 0,
  "estimated_completion": "2026-02-13T11:00:00Z"
}
```

#### GET /api/v1/stt/{transcription_id}

Get a specific transcription by ID.

**Response:** Same as upload response.

#### DELETE /api/v1/stt/{transcription_id}

Delete a transcription.

**Response:**
```json
{
  "success": true,
  "message": "Transcription deleted"
}
```

---

### Text-to-Speech (TTS)

#### GET /api/v1/tts/voices

List all available voices.

**Response:**
```json
{
  "voices": [
    {
      "id": "af_bella",
      "name": "Bella",
      "language": "en-US",
      "gender": "female",
      "preview_url": "/api/v1/tts/preview/af_bella",
      "traits": ["warm", "professional"]
    },
    {
      "id": "am_adam",
      "name": "Adam",
      "language": "en-US",
      "gender": "male",
      "preview_url": "/api/v1/tts/preview/am_adam",
      "traits": ["clear", "authoritative"]
    }
  ],
  "count": 300
}
```

#### POST /api/v1/tts/synthesize

Generate speech from text.

**Request:**
```json
{
  "text": "Hello, this is a test of the text to speech system.",
  "voice_id": "af_bella",
  "speed": 1.0,
  "format": "mp3"
}
```

**Response:**
- **Content-Type:** `audio/mpeg`
- **Body:** Audio file bytes

#### POST /api/v1/tts/synthesize/stream

Stream audio in real-time (sentence-by-sentence).

**Request:**
```json
{
  "text": "This is a long text that will be streamed sentence by sentence.",
  "voice_id": "af_bella"
}
```

**Response:**
- **Content-Type:** `audio/mpeg` (chunked)
- TTFB: <100ms

#### POST /api/v1/tts/clone

Clone a voice from sample audio.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `audio_sample`: 10-30 second voice sample
  - `voice_name": "My Custom Voice"

**Response:**
```json
{
  "voice_id": "custom_voice_abc123",
  "name": "My Custom Voice",
  "status": "ready",
  "preview_url": "/api/v1/tts/preview/custom_voice_abc123"
}
```

---

### Audio Processing

#### POST /api/v1/audio/separate

Separate audio sources (vocals, drums, bass, other).

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `file`: Audio file (MP3, WAV)
  - `stems`: ["vocals", "drums", "bass", "other"]

**Response:**
```json
{
  "job_id": "sep_abc123",
  "status": "processing",
  "estimated_time": 30
}
```

#### GET /api/v1/audio/separate/{job_id}

Get separation results.

**Response:**
```json
{
  "job_id": "sep_abc123",
  "status": "completed",
  "stems": {
    "vocals": "/uploads/separated/vocals.mp3",
    "drums": "/uploads/separated/drums.mp3",
    "bass": "/uploads/separated/bass.mp3",
    "other": "/uploads/separated/other.mp3"
  }
}
```

#### POST /api/v1/audio/enhance

Enhance audio quality (super-resolution).

**Request:**
```json
{
  "file_id": 123,
  "target_sample_rate": 48000,
  "noise_reduction": true
}
```

**Response:**
```json
{
  "job_id": "enh_abc123",
  "status": "processing",
  "original_quality": "16kHz",
  "target_quality": "48kHz"
}
```

---

### Transcript Management

#### GET /api/v1/transcripts

List all transcripts with pagination.

**Query Parameters:**
- `page`: Page number (default: 1)
- `limit`: Items per page (default: 20, max: 100)
- `search`: Search text
- `language`: Filter by language
- `date_from`: Start date (ISO 8601)
- `date_to`: End date (ISO 8601)

**Response:**
```json
{
  "items": [
    {
      "id": 123,
      "text_preview": "Hello world...",
      "language": "en",
      "duration": 45.5,
      "created_at": "2024-01-15T10:30:00Z"
    }
  ],
  "total": 150,
  "page": 1,
  "pages": 8
}
```

#### GET /api/v1/transcripts/{id}/export

Export transcript in various formats.

**Query Parameters:**
- `format`: txt, srt, vtt, pdf, json

**Response:** File download

#### POST /api/v1/transcripts/{id}/share

Create a shareable link.

**Request:**
```json
{
  "expires_in_days": 7,
  "password": "optional_password"
}
```

**Response:**
```json
{
  "share_url": "https://voiceforge.io/s/abc123",
  "expires_at": "2024-01-22T10:30:00Z"
}
```

---

### WebSocket Real-Time Streaming

#### WebSocket /ws/transcribe

Real-time transcription streaming.

**Connection:**
```javascript
const ws = new WebSocket('ws://localhost:8000/ws/transcribe?client_id=my_client');
```

**Start Transcription:**
```json
{
  "type": "start",
  "config": {
    "language": "en-US",
    "model": "whisper-tiny",
    "enable_diarization": false
  }
}
```

**Send Audio Chunk:**
```json
{
  "type": "audio",
  "data": "base64_encoded_audio_chunk"
}
```

**Partial Result:**
```json
{
  "type": "partial",
  "text": "Hello world",
  "confidence": 0.95,
  "timestamp": "2026-02-13T10:30:00Z",
  "is_final": false
}
```

**Final Result:**
```json
{
  "type": "final",
  "text": "Hello world, this is a complete sentence.",
  "duration": 3.5,
  "word_count": 7,
  "timestamp": "2026-02-13T10:30:05Z"
}
```

**Stop:**
```json
{
  "type": "stop"
}
```

---

### AI Analysis

#### POST /api/v1/analyze/sentiment

Analyze sentiment of text.

**Request:**
```json
{
  "text": "This product is absolutely amazing! I love it."
}
```

**Response:**
```json
{
  "polarity": 0.8,
  "subjectivity": 0.9,
  "overall": "positive",
  "confidence": 0.95
}
```

#### POST /api/v1/analyze/keywords

Extract keywords from text.

**Request:**
```json
{
  "text": "Machine learning is transforming how we build software applications.",
  "count": 5
}
```

**Response:**
```json
{
  "keywords": [
    {"word": "machine learning", "score": 0.95},
    {"word": "software", "score": 0.82},
    {"word": "applications", "score": 0.78},
    {"word": "transforming", "score": 0.71},
    {"word": "build", "score": 0.65}
  ]
}
```

#### POST /api/v1/analyze/summarize

Generate a summary of text.

**Request:**
```json
{
  "text": "Long text here...",
  "ratio": 0.2,
  "method": "extractive"
}
```

**Response:**
```json
{
  "summary": "Key points from the text...",
  "original_length": 5000,
  "summary_length": 150,
  "compression_ratio": 0.03
}
```

#### POST /api/v1/analyze/emotion

Detect emotions in audio/text.

**Request:**
```json
{
  "transcription_id": 123,
  "modality": "audio"  // or "text", "multimodal"
}
```

**Response:**
```json
{
  "emotions": {
    "happy": 0.65,
    "neutral": 0.25,
    "sad": 0.08,
    "angry": 0.02
  },
  "dominant": "happy",
  "confidence": 0.92
}
```

---

### Security & Biometrics

#### POST /api/v1/security/voice/enroll

Enroll voice for biometric verification.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `voice_samples[]`: 3-5 voice samples (5-10 seconds each)

**Response:**
```json
{
  "enrollment_id": "env_abc123",
  "status": "active",
  "voiceprint_created": true
}
```

#### POST /api/v1/security/voice/verify

Verify voice against enrolled voiceprint.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `voice_sample`: Voice sample to verify
  - `enrollment_id": "env_abc123"

**Response:**
```json
{
  "match": true,
  "confidence": 0.94,
  "score": 0.87,
  "threshold": 0.75
}
```

#### POST /api/v1/security/deepfake/detect

Detect synthetic or manipulated audio.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `audio`: Audio file to analyze

**Response:**
```json
{
  "is_fake": false,
  "confidence": 0.98,
  "model_scores": {
    "aasist": 0.02,
    "rawnet3": 0.01
  },
  "indicators": []
}
```

---

## Error Handling

### Error Response Format

All errors follow this format:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid request parameters",
    "details": {
      "field": "language",
      "issue": "Unsupported language code"
    },
    "timestamp": "2026-02-13T10:30:00Z",
    "request_id": "req_abc123"
  }
}
```

### Common Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `AUTHENTICATION_ERROR` | 401 | Invalid or missing token |
| `AUTHORIZATION_ERROR` | 403 | Insufficient permissions |
| `NOT_FOUND` | 404 | Resource doesn't exist |
| `VALIDATION_ERROR` | 422 | Invalid request data |
| `RATE_LIMIT_EXCEEDED` | 429 | Too many requests |
| `INTERNAL_ERROR` | 500 | Server error |
| `SERVICE_UNAVAILABLE` | 503 | Service temporarily down |

---

## Rate Limiting

Rate limits are applied per API key:

| Endpoint Type | Limit | Window |
|--------------|-------|--------|
| Authentication | 5 | per minute |
| STT Upload | 10 | per minute |
| TTS Synthesis | 30 | per minute |
| Analysis | 60 | per minute |
| All Others | 100 | per minute |

**Rate Limit Headers:**
```http
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1707820800
```

---

## SDK Examples

### Python

```python
import requests

# Upload and transcribe
url = "http://localhost:8000/api/v1/stt/upload"
headers = {"Authorization": "Bearer YOUR_TOKEN"}
files = {"file": open("audio.mp3", "rb")}
data = {"language": "en", "enable_diarization": True}

response = requests.post(url, headers=headers, files=files, data=data)
transcript = response.json()
print(f"Text: {transcript['text']}")
```

### JavaScript

```javascript
// WebSocket streaming
const ws = new WebSocket('ws://localhost:8000/ws/transcribe');

ws.onopen = () => {
  ws.send(JSON.stringify({
    type: 'start',
    config: { language: 'en-US' }
  }));
};

ws.onmessage = (event) => {
  const result = JSON.parse(event.data);
  console.log(result.text);
};
```

### cURL

```bash
# Upload audio
curl -X POST http://localhost:8000/api/v1/stt/upload \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@audio.mp3" \
  -F "language=en"
```

---

## OpenAPI Specification

Interactive API documentation is available at:

**Development:** http://localhost:8000/docs  
**Production:** https://api.voiceforge.example.com/docs

---

*Last Updated: February 2026 | API Version 1.0*

# VoiceForge API Reference

Complete API documentation for VoiceForge v1.0.

---

## Base URL

- **Development:** `http://localhost:8000`
- **Production:** `https://api.voiceforge.example.com`

---

## Authentication

Most endpoints require authentication via JWT Bearer token.

```http
Authorization: Bearer <token>
```

### Getting a Token

**POST** `/api/v1/auth/login`

**Request (Form Data):**
```
username: user@example.com
password: strongpassword123
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

---

## Core Endpoints

### Health Check

#### GET /health

Check if the API is running.

**Response:**
```json
{
  "status": "healthy",
  "service": "voiceforge-api",
  "version": "4.0.0",
  "timestamp": "2026-02-13T10:30:00Z"
}
```

#### GET /health/memory

Get current memory usage and loaded models.

**Response:**
```json
{
  "memory_mb": 1523.4,
  "loaded_models": ["whisper-large-v3", "kokoro-82m"],
  "models_detail": {
    "whisper-large-v3": {
      "loaded": true,
      "idle_seconds": 45.2,
      "memory_mb": 1200
    }
  },
  "cache_stats": {
    "hits": 1234,
    "misses": 56,
    "hit_rate": 0.956
  }
}
```

#### POST /health/memory/cleanup

Unload idle models to free memory.

**Response:**
```json
{
  "unloaded_models": ["whisper-large-v3"],
  "memory_freed_mb": 1200,
  "current_memory_mb": 323.4
}
```

---

### Authentication

#### POST /api/v1/auth/register

Register a new user.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "strongpassword123",
  "name": "Jane Doe"
}
```

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "name": "Jane Doe",
  "created_at": "2024-01-01T10:00:00Z"
}
```

#### POST /api/v1/auth/login

Login to get a JWT token.

**Request (Form Data):**
```
username: user@example.com
password: strongpassword123
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

#### GET /api/v1/auth/me

Get current user profile.

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "name": "Jane Doe",
  "created_at": "2024-01-01T10:00:00Z",
  "api_key": "vf_live_abc123xyz",
  "usage_stats": {
    "transcriptions_this_month": 45,
    "minutes_processed": 180
  }
}
```

---

### Speech-to-Text (STT)

#### POST /api/v1/stt/upload

Upload and transcribe an audio file.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `file`: Audio file (MP3, WAV, M4A, OGG, FLAC, max 500MB)
  - `language`: Optional language code (e.g., "en-US", "es-ES")
  - `enable_diarization`: Boolean, enable speaker identification
  - `enable_pii_redaction`: Boolean, remove sensitive information
  - `quality_mode`: Boolean, slower but more accurate
  - `isolate_vocals`: Boolean, separate vocals from background

**Response:**
```json
{
  "id": 123,
  "text": "Hello world, this is a test transcription...",
  "language": "en",
  "confidence": 0.95,
  "duration": 45.5,
  "processing_time": 3.2,
  "rtfx": 14.2,
  "segments": [
    {
      "start_time": 0.0,
      "end_time": 3.5,
      "text": "Hello world",
      "speaker": "SPEAKER_1",
      "confidence": 0.98,
      "words": [
        {"word": "Hello", "start": 0.0, "end": 0.8, "confidence": 0.99},
        {"word": "world", "start": 0.9, "end": 1.5, "confidence": 0.97}
      ]
    }
  ],
  "sentiment": {
    "polarity": 0.2,
    "subjectivity": 0.3,
    "overall": "positive"
  },
  "keywords": ["hello", "world", "test"],
  "summary": "A short test recording demonstrating the transcription service."
}
```

#### POST /api/v1/stt/batch

Process multiple audio files in batch.

**Request:**
```json
{
  "file_ids": [1, 2, 3],
  "language": "en",
  "enable_diarization": true
}
```

**Response:**
```json
{
  "batch_id": "batch_abc123",
  "status": "processing",
  "total_files": 3,
  "completed": 0,
  "estimated_completion": "2026-02-13T11:00:00Z"
}
```

#### GET /api/v1/stt/{transcription_id}

Get a specific transcription by ID.

**Response:** Same as upload response.

#### DELETE /api/v1/stt/{transcription_id}

Delete a transcription.

**Response:**
```json
{
  "success": true,
  "message": "Transcription deleted"
}
```

---

### Text-to-Speech (TTS)

#### GET /api/v1/tts/voices

List all available voices.

**Response:**
```json
{
  "voices": [
    {
      "id": "af_bella",
      "name": "Bella",
      "language": "en-US",
      "gender": "female",
      "preview_url": "/api/v1/tts/preview/af_bella",
      "traits": ["warm", "professional"]
    },
    {
      "id": "am_adam",
      "name": "Adam",
      "language": "en-US",
      "gender": "male",
      "preview_url": "/api/v1/tts/preview/am_adam",
      "traits": ["clear", "authoritative"]
    }
  ],
  "count": 300
}
```

#### POST /api/v1/tts/synthesize

Generate speech from text.

**Request:**
```json
{
  "text": "Hello, this is a test of the text to speech system.",
  "voice_id": "af_bella",
  "speed": 1.0,
  "format": "mp3"
}
```

**Response:**
- **Content-Type:** `audio/mpeg`
- **Body:** Audio file bytes

#### POST /api/v1/tts/synthesize/stream

Stream audio in real-time (sentence-by-sentence).

**Request:**
```json
{
  "text": "This is a long text that will be streamed sentence by sentence.",
  "voice_id": "af_bella"
}
```

**Response:**
- **Content-Type:** `audio/mpeg` (chunked)
- TTFB: <100ms

#### POST /api/v1/tts/clone

Clone a voice from sample audio.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `audio_sample`: 10-30 second voice sample
  - `voice_name": "My Custom Voice"

**Response:**
```json
{
  "voice_id": "custom_voice_abc123",
  "name": "My Custom Voice",
  "status": "ready",
  "preview_url": "/api/v1/tts/preview/custom_voice_abc123"
}
```

---

### Audio Processing

#### POST /api/v1/audio/separate

Separate audio sources (vocals, drums, bass, other).

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `file`: Audio file (MP3, WAV)
  - `stems`: ["vocals", "drums", "bass", "other"]

**Response:**
```json
{
  "job_id": "sep_abc123",
  "status": "processing",
  "estimated_time": 30
}
```

#### GET /api/v1/audio/separate/{job_id}

Get separation results.

**Response:**
```json
{
  "job_id": "sep_abc123",
  "status": "completed",
  "stems": {
    "vocals": "/uploads/separated/vocals.mp3",
    "drums": "/uploads/separated/drums.mp3",
    "bass": "/uploads/separated/bass.mp3",
    "other": "/uploads/separated/other.mp3"
  }
}
```

#### POST /api/v1/audio/enhance

Enhance audio quality (super-resolution).

**Request:**
```json
{
  "file_id": 123,
  "target_sample_rate": 48000,
  "noise_reduction": true
}
```

**Response:**
```json
{
  "job_id": "enh_abc123",
  "status": "processing",
  "original_quality": "16kHz",
  "target_quality": "48kHz"
}
```

---

### Transcript Management

#### GET /api/v1/transcripts

List all transcripts with pagination.

**Query Parameters:**
- `page`: Page number (default: 1)
- `limit`: Items per page (default: 20, max: 100)
- `search`: Search text
- `language`: Filter by language
- `date_from`: Start date (ISO 8601)
- `date_to`: End date (ISO 8601)

**Response:**
```json
{
  "items": [
    {
      "id": 123,
      "text_preview": "Hello world...",
      "language": "en",
      "duration": 45.5,
      "created_at": "2024-01-15T10:30:00Z"
    }
  ],
  "total": 150,
  "page": 1,
  "pages": 8
}
```

#### GET /api/v1/transcripts/{id}/export

Export transcript in various formats.

**Query Parameters:**
- `format`: txt, srt, vtt, pdf, json

**Response:** File download

#### POST /api/v1/transcripts/{id}/share

Create a shareable link.

**Request:**
```json
{
  "expires_in_days": 7,
  "password": "optional_password"
}
```

**Response:**
```json
{
  "share_url": "https://voiceforge.io/s/abc123",
  "expires_at": "2024-01-22T10:30:00Z"
}
```

---

### WebSocket Real-Time Streaming

#### WebSocket /ws/transcribe

Real-time transcription streaming.

**Connection:**
```javascript
const ws = new WebSocket('ws://localhost:8000/ws/transcribe?client_id=my_client');
```

**Start Transcription:**
```json
{
  "type": "start",
  "config": {
    "language": "en-US",
    "model": "whisper-tiny",
    "enable_diarization": false
  }
}
```

**Send Audio Chunk:**
```json
{
  "type": "audio",
  "data": "base64_encoded_audio_chunk"
}
```

**Partial Result:**
```json
{
  "type": "partial",
  "text": "Hello world",
  "confidence": 0.95,
  "timestamp": "2026-02-13T10:30:00Z",
  "is_final": false
}
```

**Final Result:**
```json
{
  "type": "final",
  "text": "Hello world, this is a complete sentence.",
  "duration": 3.5,
  "word_count": 7,
  "timestamp": "2026-02-13T10:30:05Z"
}
```

**Stop:**
```json
{
  "type": "stop"
}
```

---

### AI Analysis

#### POST /api/v1/analyze/sentiment

Analyze sentiment of text.

**Request:**
```json
{
  "text": "This product is absolutely amazing! I love it."
}
```

**Response:**
```json
{
  "polarity": 0.8,
  "subjectivity": 0.9,
  "overall": "positive",
  "confidence": 0.95
}
```

#### POST /api/v1/analyze/keywords

Extract keywords from text.

**Request:**
```json
{
  "text": "Machine learning is transforming how we build software applications.",
  "count": 5
}
```

**Response:**
```json
{
  "keywords": [
    {"word": "machine learning", "score": 0.95},
    {"word": "software", "score": 0.82},
    {"word": "applications", "score": 0.78},
    {"word": "transforming", "score": 0.71},
    {"word": "build", "score": 0.65}
  ]
}
```

#### POST /api/v1/analyze/summarize

Generate a summary of text.

**Request:**
```json
{
  "text": "Long text here...",
  "ratio": 0.2,
  "method": "extractive"
}
```

**Response:**
```json
{
  "summary": "Key points from the text...",
  "original_length": 5000,
  "summary_length": 150,
  "compression_ratio": 0.03
}
```

#### POST /api/v1/analyze/emotion

Detect emotions in audio/text.

**Request:**
```json
{
  "transcription_id": 123,
  "modality": "audio"  // or "text", "multimodal"
}
```

**Response:**
```json
{
  "emotions": {
    "happy": 0.65,
    "neutral": 0.25,
    "sad": 0.08,
    "angry": 0.02
  },
  "dominant": "happy",
  "confidence": 0.92
}
```

---

### Security & Biometrics

#### POST /api/v1/security/voice/enroll

Enroll voice for biometric verification.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `voice_samples[]`: 3-5 voice samples (5-10 seconds each)

**Response:**
```json
{
  "enrollment_id": "env_abc123",
  "status": "active",
  "voiceprint_created": true
}
```

#### POST /api/v1/security/voice/verify

Verify voice against enrolled voiceprint.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `voice_sample`: Voice sample to verify
  - `enrollment_id": "env_abc123"

**Response:**
```json
{
  "match": true,
  "confidence": 0.94,
  "score": 0.87,
  "threshold": 0.75
}
```

#### POST /api/v1/security/deepfake/detect

Detect synthetic or manipulated audio.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `audio`: Audio file to analyze

**Response:**
```json
{
  "is_fake": false,
  "confidence": 0.98,
  "model_scores": {
    "aasist": 0.02,
    "rawnet3": 0.01
  },
  "indicators": []
}
```

---

## Error Handling

### Error Response Format

All errors follow this format:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid request parameters",
    "details": {
      "field": "language",
      "issue": "Unsupported language code"
    },
    "timestamp": "2026-02-13T10:30:00Z",
    "request_id": "req_abc123"
  }
}
```

### Common Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `AUTHENTICATION_ERROR` | 401 | Invalid or missing token |
| `AUTHORIZATION_ERROR` | 403 | Insufficient permissions |
| `NOT_FOUND` | 404 | Resource doesn't exist |
| `VALIDATION_ERROR` | 422 | Invalid request data |
| `RATE_LIMIT_EXCEEDED` | 429 | Too many requests |
| `INTERNAL_ERROR` | 500 | Server error |
| `SERVICE_UNAVAILABLE` | 503 | Service temporarily down |

---

## Rate Limiting

Rate limits are applied per API key:

| Endpoint Type | Limit | Window |
|--------------|-------|--------|
| Authentication | 5 | per minute |
| STT Upload | 10 | per minute |
| TTS Synthesis | 30 | per minute |
| Analysis | 60 | per minute |
| All Others | 100 | per minute |

**Rate Limit Headers:**
```http
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1707820800
```

---

## SDK Examples

### Python

```python
import requests

# Upload and transcribe
url = "http://localhost:8000/api/v1/stt/upload"
headers = {"Authorization": "Bearer YOUR_TOKEN"}
files = {"file": open("audio.mp3", "rb")}
data = {"language": "en", "enable_diarization": True}

response = requests.post(url, headers=headers, files=files, data=data)
transcript = response.json()
print(f"Text: {transcript['text']}")
```

### JavaScript

```javascript
// WebSocket streaming
const ws = new WebSocket('ws://localhost:8000/ws/transcribe');

ws.onopen = () => {
  ws.send(JSON.stringify({
    type: 'start',
    config: { language: 'en-US' }
  }));
};

ws.onmessage = (event) => {
  const result = JSON.parse(event.data);
  console.log(result.text);
};
```

### cURL

```bash
# Upload audio
curl -X POST http://localhost:8000/api/v1/stt/upload \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@audio.mp3" \
  -F "language=en"
```

---

## OpenAPI Specification

Interactive API documentation is available at:

**Development:** http://localhost:8000/docs  
**Production:** https://api.voiceforge.example.com/docs

---

*Last Updated: February 2026 | API Version 1.0*

# VoiceForge API Reference

Complete API documentation for VoiceForge v1.0.

---

## Base URL

- **Development:** `http://localhost:8000`
- **Production:** `https://api.voiceforge.example.com`

---

## Authentication

Most endpoints require authentication via JWT Bearer token.

```http
Authorization: Bearer <token>
```

### Getting a Token

**POST** `/api/v1/auth/login`

**Request (Form Data):**
```
username: user@example.com
password: strongpassword123
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

---

## Core Endpoints

### Health Check

#### GET /health

Check if the API is running.

**Response:**
```json
{
  "status": "healthy",
  "service": "voiceforge-api",
  "version": "4.0.0",
  "timestamp": "2026-02-13T10:30:00Z"
}
```

#### GET /health/memory

Get current memory usage and loaded models.

**Response:**
```json
{
  "memory_mb": 1523.4,
  "loaded_models": ["whisper-large-v3", "kokoro-82m"],
  "models_detail": {
    "whisper-large-v3": {
      "loaded": true,
      "idle_seconds": 45.2,
      "memory_mb": 1200
    }
  },
  "cache_stats": {
    "hits": 1234,
    "misses": 56,
    "hit_rate": 0.956
  }
}
```

#### POST /health/memory/cleanup

Unload idle models to free memory.

**Response:**
```json
{
  "unloaded_models": ["whisper-large-v3"],
  "memory_freed_mb": 1200,
  "current_memory_mb": 323.4
}
```

---

### Authentication

#### POST /api/v1/auth/register

Register a new user.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "strongpassword123",
  "name": "Jane Doe"
}
```

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "name": "Jane Doe",
  "created_at": "2024-01-01T10:00:00Z"
}
```

#### POST /api/v1/auth/login

Login to get a JWT token.

**Request (Form Data):**
```
username: user@example.com
password: strongpassword123
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

#### GET /api/v1/auth/me

Get current user profile.

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "name": "Jane Doe",
  "created_at": "2024-01-01T10:00:00Z",
  "api_key": "vf_live_abc123xyz",
  "usage_stats": {
    "transcriptions_this_month": 45,
    "minutes_processed": 180
  }
}
```

---

### Speech-to-Text (STT)

#### POST /api/v1/stt/upload

Upload and transcribe an audio file.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `file`: Audio file (MP3, WAV, M4A, OGG, FLAC, max 500MB)
  - `language`: Optional language code (e.g., "en-US", "es-ES")
  - `enable_diarization`: Boolean, enable speaker identification
  - `enable_pii_redaction`: Boolean, remove sensitive information
  - `quality_mode`: Boolean, slower but more accurate
  - `isolate_vocals`: Boolean, separate vocals from background

**Response:**
```json
{
  "id": 123,
  "text": "Hello world, this is a test transcription...",
  "language": "en",
  "confidence": 0.95,
  "duration": 45.5,
  "processing_time": 3.2,
  "rtfx": 14.2,
  "segments": [
    {
      "start_time": 0.0,
      "end_time": 3.5,
      "text": "Hello world",
      "speaker": "SPEAKER_1",
      "confidence": 0.98,
      "words": [
        {"word": "Hello", "start": 0.0, "end": 0.8, "confidence": 0.99},
        {"word": "world", "start": 0.9, "end": 1.5, "confidence": 0.97}
      ]
    }
  ],
  "sentiment": {
    "polarity": 0.2,
    "subjectivity": 0.3,
    "overall": "positive"
  },
  "keywords": ["hello", "world", "test"],
  "summary": "A short test recording demonstrating the transcription service."
}
```

#### POST /api/v1/stt/batch

Process multiple audio files in batch.

**Request:**
```json
{
  "file_ids": [1, 2, 3],
  "language": "en",
  "enable_diarization": true
}
```

**Response:**
```json
{
  "batch_id": "batch_abc123",
  "status": "processing",
  "total_files": 3,
  "completed": 0,
  "estimated_completion": "2026-02-13T11:00:00Z"
}
```

#### GET /api/v1/stt/{transcription_id}

Get a specific transcription by ID.

**Response:** Same as upload response.

#### DELETE /api/v1/stt/{transcription_id}

Delete a transcription.

**Response:**
```json
{
  "success": true,
  "message": "Transcription deleted"
}
```

---

### Text-to-Speech (TTS)

#### GET /api/v1/tts/voices

List all available voices.

**Response:**
```json
{
  "voices": [
    {
      "id": "af_bella",
      "name": "Bella",
      "language": "en-US",
      "gender": "female",
      "preview_url": "/api/v1/tts/preview/af_bella",
      "traits": ["warm", "professional"]
    },
    {
      "id": "am_adam",
      "name": "Adam",
      "language": "en-US",
      "gender": "male",
      "preview_url": "/api/v1/tts/preview/am_adam",
      "traits": ["clear", "authoritative"]
    }
  ],
  "count": 300
}
```

#### POST /api/v1/tts/synthesize

Generate speech from text.

**Request:**
```json
{
  "text": "Hello, this is a test of the text to speech system.",
  "voice_id": "af_bella",
  "speed": 1.0,
  "format": "mp3"
}
```

**Response:**
- **Content-Type:** `audio/mpeg`
- **Body:** Audio file bytes

#### POST /api/v1/tts/synthesize/stream

Stream audio in real-time (sentence-by-sentence).

**Request:**
```json
{
  "text": "This is a long text that will be streamed sentence by sentence.",
  "voice_id": "af_bella"
}
```

**Response:**
- **Content-Type:** `audio/mpeg` (chunked)
- TTFB: <100ms

#### POST /api/v1/tts/clone

Clone a voice from sample audio.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `audio_sample`: 10-30 second voice sample
  - `voice_name": "My Custom Voice"

**Response:**
```json
{
  "voice_id": "custom_voice_abc123",
  "name": "My Custom Voice",
  "status": "ready",
  "preview_url": "/api/v1/tts/preview/custom_voice_abc123"
}
```

---

### Audio Processing

#### POST /api/v1/audio/separate

Separate audio sources (vocals, drums, bass, other).

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `file`: Audio file (MP3, WAV)
  - `stems`: ["vocals", "drums", "bass", "other"]

**Response:**
```json
{
  "job_id": "sep_abc123",
  "status": "processing",
  "estimated_time": 30
}
```

#### GET /api/v1/audio/separate/{job_id}

Get separation results.

**Response:**
```json
{
  "job_id": "sep_abc123",
  "status": "completed",
  "stems": {
    "vocals": "/uploads/separated/vocals.mp3",
    "drums": "/uploads/separated/drums.mp3",
    "bass": "/uploads/separated/bass.mp3",
    "other": "/uploads/separated/other.mp3"
  }
}
```

#### POST /api/v1/audio/enhance

Enhance audio quality (super-resolution).

**Request:**
```json
{
  "file_id": 123,
  "target_sample_rate": 48000,
  "noise_reduction": true
}
```

**Response:**
```json
{
  "job_id": "enh_abc123",
  "status": "processing",
  "original_quality": "16kHz",
  "target_quality": "48kHz"
}
```

---

### Transcript Management

#### GET /api/v1/transcripts

List all transcripts with pagination.

**Query Parameters:**
- `page`: Page number (default: 1)
- `limit`: Items per page (default: 20, max: 100)
- `search`: Search text
- `language`: Filter by language
- `date_from`: Start date (ISO 8601)
- `date_to`: End date (ISO 8601)

**Response:**
```json
{
  "items": [
    {
      "id": 123,
      "text_preview": "Hello world...",
      "language": "en",
      "duration": 45.5,
      "created_at": "2024-01-15T10:30:00Z"
    }
  ],
  "total": 150,
  "page": 1,
  "pages": 8
}
```

#### GET /api/v1/transcripts/{id}/export

Export transcript in various formats.

**Query Parameters:**
- `format`: txt, srt, vtt, pdf, json

**Response:** File download

#### POST /api/v1/transcripts/{id}/share

Create a shareable link.

**Request:**
```json
{
  "expires_in_days": 7,
  "password": "optional_password"
}
```

**Response:**
```json
{
  "share_url": "https://voiceforge.io/s/abc123",
  "expires_at": "2024-01-22T10:30:00Z"
}
```

---

### WebSocket Real-Time Streaming

#### WebSocket /ws/transcribe

Real-time transcription streaming.

**Connection:**
```javascript
const ws = new WebSocket('ws://localhost:8000/ws/transcribe?client_id=my_client');
```

**Start Transcription:**
```json
{
  "type": "start",
  "config": {
    "language": "en-US",
    "model": "whisper-tiny",
    "enable_diarization": false
  }
}
```

**Send Audio Chunk:**
```json
{
  "type": "audio",
  "data": "base64_encoded_audio_chunk"
}
```

**Partial Result:**
```json
{
  "type": "partial",
  "text": "Hello world",
  "confidence": 0.95,
  "timestamp": "2026-02-13T10:30:00Z",
  "is_final": false
}
```

**Final Result:**
```json
{
  "type": "final",
  "text": "Hello world, this is a complete sentence.",
  "duration": 3.5,
  "word_count": 7,
  "timestamp": "2026-02-13T10:30:05Z"
}
```

**Stop:**
```json
{
  "type": "stop"
}
```

---

### AI Analysis

#### POST /api/v1/analyze/sentiment

Analyze sentiment of text.

**Request:**
```json
{
  "text": "This product is absolutely amazing! I love it."
}
```

**Response:**
```json
{
  "polarity": 0.8,
  "subjectivity": 0.9,
  "overall": "positive",
  "confidence": 0.95
}
```

#### POST /api/v1/analyze/keywords

Extract keywords from text.

**Request:**
```json
{
  "text": "Machine learning is transforming how we build software applications.",
  "count": 5
}
```

**Response:**
```json
{
  "keywords": [
    {"word": "machine learning", "score": 0.95},
    {"word": "software", "score": 0.82},
    {"word": "applications", "score": 0.78},
    {"word": "transforming", "score": 0.71},
    {"word": "build", "score": 0.65}
  ]
}
```

#### POST /api/v1/analyze/summarize

Generate a summary of text.

**Request:**
```json
{
  "text": "Long text here...",
  "ratio": 0.2,
  "method": "extractive"
}
```

**Response:**
```json
{
  "summary": "Key points from the text...",
  "original_length": 5000,
  "summary_length": 150,
  "compression_ratio": 0.03
}
```

#### POST /api/v1/analyze/emotion

Detect emotions in audio/text.

**Request:**
```json
{
  "transcription_id": 123,
  "modality": "audio"  // or "text", "multimodal"
}
```

**Response:**
```json
{
  "emotions": {
    "happy": 0.65,
    "neutral": 0.25,
    "sad": 0.08,
    "angry": 0.02
  },
  "dominant": "happy",
  "confidence": 0.92
}
```

---

### Security & Biometrics

#### POST /api/v1/security/voice/enroll

Enroll voice for biometric verification.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `voice_samples[]`: 3-5 voice samples (5-10 seconds each)

**Response:**
```json
{
  "enrollment_id": "env_abc123",
  "status": "active",
  "voiceprint_created": true
}
```

#### POST /api/v1/security/voice/verify

Verify voice against enrolled voiceprint.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `voice_sample`: Voice sample to verify
  - `enrollment_id": "env_abc123"

**Response:**
```json
{
  "match": true,
  "confidence": 0.94,
  "score": 0.87,
  "threshold": 0.75
}
```

#### POST /api/v1/security/deepfake/detect

Detect synthetic or manipulated audio.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `audio`: Audio file to analyze

**Response:**
```json
{
  "is_fake": false,
  "confidence": 0.98,
  "model_scores": {
    "aasist": 0.02,
    "rawnet3": 0.01
  },
  "indicators": []
}
```

---

## Error Handling

### Error Response Format

All errors follow this format:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid request parameters",
    "details": {
      "field": "language",
      "issue": "Unsupported language code"
    },
    "timestamp": "2026-02-13T10:30:00Z",
    "request_id": "req_abc123"
  }
}
```

### Common Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `AUTHENTICATION_ERROR` | 401 | Invalid or missing token |
| `AUTHORIZATION_ERROR` | 403 | Insufficient permissions |
| `NOT_FOUND` | 404 | Resource doesn't exist |
| `VALIDATION_ERROR` | 422 | Invalid request data |
| `RATE_LIMIT_EXCEEDED` | 429 | Too many requests |
| `INTERNAL_ERROR` | 500 | Server error |
| `SERVICE_UNAVAILABLE` | 503 | Service temporarily down |

---

## Rate Limiting

Rate limits are applied per API key:

| Endpoint Type | Limit | Window |
|--------------|-------|--------|
| Authentication | 5 | per minute |
| STT Upload | 10 | per minute |
| TTS Synthesis | 30 | per minute |
| Analysis | 60 | per minute |
| All Others | 100 | per minute |

**Rate Limit Headers:**
```http
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1707820800
```

---

## SDK Examples

### Python

```python
import requests

# Upload and transcribe
url = "http://localhost:8000/api/v1/stt/upload"
headers = {"Authorization": "Bearer YOUR_TOKEN"}
files = {"file": open("audio.mp3", "rb")}
data = {"language": "en", "enable_diarization": True}

response = requests.post(url, headers=headers, files=files, data=data)
transcript = response.json()
print(f"Text: {transcript['text']}")
```

### JavaScript

```javascript
// WebSocket streaming
const ws = new WebSocket('ws://localhost:8000/ws/transcribe');

ws.onopen = () => {
  ws.send(JSON.stringify({
    type: 'start',
    config: { language: 'en-US' }
  }));
};

ws.onmessage = (event) => {
  const result = JSON.parse(event.data);
  console.log(result.text);
};
```

### cURL

```bash
# Upload audio
curl -X POST http://localhost:8000/api/v1/stt/upload \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@audio.mp3" \
  -F "language=en"
```

---

## OpenAPI Specification

Interactive API documentation is available at:

**Development:** http://localhost:8000/docs  
**Production:** https://api.voiceforge.example.com/docs

---

*Last Updated: February 2026 | API Version 1.0*

# VoiceForge API Reference

Complete API documentation for VoiceForge v1.0.

---

## Base URL

- **Development:** `http://localhost:8000`
- **Production:** `https://api.voiceforge.example.com`

---

## Authentication

Most endpoints require authentication via JWT Bearer token.

```http
Authorization: Bearer <token>
```

### Getting a Token

**POST** `/api/v1/auth/login`

**Request (Form Data):**
```
username: user@example.com
password: strongpassword123
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

---

## Core Endpoints

### Health Check

#### GET /health

Check if the API is running.

**Response:**
```json
{
  "status": "healthy",
  "service": "voiceforge-api",
  "version": "4.0.0",
  "timestamp": "2026-02-13T10:30:00Z"
}
```

#### GET /health/memory

Get current memory usage and loaded models.

**Response:**
```json
{
  "memory_mb": 1523.4,
  "loaded_models": ["whisper-large-v3", "kokoro-82m"],
  "models_detail": {
    "whisper-large-v3": {
      "loaded": true,
      "idle_seconds": 45.2,
      "memory_mb": 1200
    }
  },
  "cache_stats": {
    "hits": 1234,
    "misses": 56,
    "hit_rate": 0.956
  }
}
```

#### POST /health/memory/cleanup

Unload idle models to free memory.

**Response:**
```json
{
  "unloaded_models": ["whisper-large-v3"],
  "memory_freed_mb": 1200,
  "current_memory_mb": 323.4
}
```

---

### Authentication

#### POST /api/v1/auth/register

Register a new user.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "strongpassword123",
  "name": "Jane Doe"
}
```

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "name": "Jane Doe",
  "created_at": "2024-01-01T10:00:00Z"
}
```

#### POST /api/v1/auth/login

Login to get a JWT token.

**Request (Form Data):**
```
username: user@example.com
password: strongpassword123
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

#### GET /api/v1/auth/me

Get current user profile.

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "name": "Jane Doe",
  "created_at": "2024-01-01T10:00:00Z",
  "api_key": "vf_live_abc123xyz",
  "usage_stats": {
    "transcriptions_this_month": 45,
    "minutes_processed": 180
  }
}
```

---

### Speech-to-Text (STT)

#### POST /api/v1/stt/upload

Upload and transcribe an audio file.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `file`: Audio file (MP3, WAV, M4A, OGG, FLAC, max 500MB)
  - `language`: Optional language code (e.g., "en-US", "es-ES")
  - `enable_diarization`: Boolean, enable speaker identification
  - `enable_pii_redaction`: Boolean, remove sensitive information
  - `quality_mode`: Boolean, slower but more accurate
  - `isolate_vocals`: Boolean, separate vocals from background

**Response:**
```json
{
  "id": 123,
  "text": "Hello world, this is a test transcription...",
  "language": "en",
  "confidence": 0.95,
  "duration": 45.5,
  "processing_time": 3.2,
  "rtfx": 14.2,
  "segments": [
    {
      "start_time": 0.0,
      "end_time": 3.5,
      "text": "Hello world",
      "speaker": "SPEAKER_1",
      "confidence": 0.98,
      "words": [
        {"word": "Hello", "start": 0.0, "end": 0.8, "confidence": 0.99},
        {"word": "world", "start": 0.9, "end": 1.5, "confidence": 0.97}
      ]
    }
  ],
  "sentiment": {
    "polarity": 0.2,
    "subjectivity": 0.3,
    "overall": "positive"
  },
  "keywords": ["hello", "world", "test"],
  "summary": "A short test recording demonstrating the transcription service."
}
```

#### POST /api/v1/stt/batch

Process multiple audio files in batch.

**Request:**
```json
{
  "file_ids": [1, 2, 3],
  "language": "en",
  "enable_diarization": true
}
```

**Response:**
```json
{
  "batch_id": "batch_abc123",
  "status": "processing",
  "total_files": 3,
  "completed": 0,
  "estimated_completion": "2026-02-13T11:00:00Z"
}
```

#### GET /api/v1/stt/{transcription_id}

Get a specific transcription by ID.

**Response:** Same as upload response.

#### DELETE /api/v1/stt/{transcription_id}

Delete a transcription.

**Response:**
```json
{
  "success": true,
  "message": "Transcription deleted"
}
```

---

### Text-to-Speech (TTS)

#### GET /api/v1/tts/voices

List all available voices.

**Response:**
```json
{
  "voices": [
    {
      "id": "af_bella",
      "name": "Bella",
      "language": "en-US",
      "gender": "female",
      "preview_url": "/api/v1/tts/preview/af_bella",
      "traits": ["warm", "professional"]
    },
    {
      "id": "am_adam",
      "name": "Adam",
      "language": "en-US",
      "gender": "male",
      "preview_url": "/api/v1/tts/preview/am_adam",
      "traits": ["clear", "authoritative"]
    }
  ],
  "count": 300
}
```

#### POST /api/v1/tts/synthesize

Generate speech from text.

**Request:**
```json
{
  "text": "Hello, this is a test of the text to speech system.",
  "voice_id": "af_bella",
  "speed": 1.0,
  "format": "mp3"
}
```

**Response:**
- **Content-Type:** `audio/mpeg`
- **Body:** Audio file bytes

#### POST /api/v1/tts/synthesize/stream

Stream audio in real-time (sentence-by-sentence).

**Request:**
```json
{
  "text": "This is a long text that will be streamed sentence by sentence.",
  "voice_id": "af_bella"
}
```

**Response:**
- **Content-Type:** `audio/mpeg` (chunked)
- TTFB: <100ms

#### POST /api/v1/tts/clone

Clone a voice from sample audio.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `audio_sample`: 10-30 second voice sample
  - `voice_name": "My Custom Voice"

**Response:**
```json
{
  "voice_id": "custom_voice_abc123",
  "name": "My Custom Voice",
  "status": "ready",
  "preview_url": "/api/v1/tts/preview/custom_voice_abc123"
}
```

---

### Audio Processing

#### POST /api/v1/audio/separate

Separate audio sources (vocals, drums, bass, other).

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `file`: Audio file (MP3, WAV)
  - `stems`: ["vocals", "drums", "bass", "other"]

**Response:**
```json
{
  "job_id": "sep_abc123",
  "status": "processing",
  "estimated_time": 30
}
```

#### GET /api/v1/audio/separate/{job_id}

Get separation results.

**Response:**
```json
{
  "job_id": "sep_abc123",
  "status": "completed",
  "stems": {
    "vocals": "/uploads/separated/vocals.mp3",
    "drums": "/uploads/separated/drums.mp3",
    "bass": "/uploads/separated/bass.mp3",
    "other": "/uploads/separated/other.mp3"
  }
}
```

#### POST /api/v1/audio/enhance

Enhance audio quality (super-resolution).

**Request:**
```json
{
  "file_id": 123,
  "target_sample_rate": 48000,
  "noise_reduction": true
}
```

**Response:**
```json
{
  "job_id": "enh_abc123",
  "status": "processing",
  "original_quality": "16kHz",
  "target_quality": "48kHz"
}
```

---

### Transcript Management

#### GET /api/v1/transcripts

List all transcripts with pagination.

**Query Parameters:**
- `page`: Page number (default: 1)
- `limit`: Items per page (default: 20, max: 100)
- `search`: Search text
- `language`: Filter by language
- `date_from`: Start date (ISO 8601)
- `date_to`: End date (ISO 8601)

**Response:**
```json
{
  "items": [
    {
      "id": 123,
      "text_preview": "Hello world...",
      "language": "en",
      "duration": 45.5,
      "created_at": "2024-01-15T10:30:00Z"
    }
  ],
  "total": 150,
  "page": 1,
  "pages": 8
}
```

#### GET /api/v1/transcripts/{id}/export

Export transcript in various formats.

**Query Parameters:**
- `format`: txt, srt, vtt, pdf, json

**Response:** File download

#### POST /api/v1/transcripts/{id}/share

Create a shareable link.

**Request:**
```json
{
  "expires_in_days": 7,
  "password": "optional_password"
}
```

**Response:**
```json
{
  "share_url": "https://voiceforge.io/s/abc123",
  "expires_at": "2024-01-22T10:30:00Z"
}
```

---

### WebSocket Real-Time Streaming

#### WebSocket /ws/transcribe

Real-time transcription streaming.

**Connection:**
```javascript
const ws = new WebSocket('ws://localhost:8000/ws/transcribe?client_id=my_client');
```

**Start Transcription:**
```json
{
  "type": "start",
  "config": {
    "language": "en-US",
    "model": "whisper-tiny",
    "enable_diarization": false
  }
}
```

**Send Audio Chunk:**
```json
{
  "type": "audio",
  "data": "base64_encoded_audio_chunk"
}
```

**Partial Result:**
```json
{
  "type": "partial",
  "text": "Hello world",
  "confidence": 0.95,
  "timestamp": "2026-02-13T10:30:00Z",
  "is_final": false
}
```

**Final Result:**
```json
{
  "type": "final",
  "text": "Hello world, this is a complete sentence.",
  "duration": 3.5,
  "word_count": 7,
  "timestamp": "2026-02-13T10:30:05Z"
}
```

**Stop:**
```json
{
  "type": "stop"
}
```

---

### AI Analysis

#### POST /api/v1/analyze/sentiment

Analyze sentiment of text.

**Request:**
```json
{
  "text": "This product is absolutely amazing! I love it."
}
```

**Response:**
```json
{
  "polarity": 0.8,
  "subjectivity": 0.9,
  "overall": "positive",
  "confidence": 0.95
}
```

#### POST /api/v1/analyze/keywords

Extract keywords from text.

**Request:**
```json
{
  "text": "Machine learning is transforming how we build software applications.",
  "count": 5
}
```

**Response:**
```json
{
  "keywords": [
    {"word": "machine learning", "score": 0.95},
    {"word": "software", "score": 0.82},
    {"word": "applications", "score": 0.78},
    {"word": "transforming", "score": 0.71},
    {"word": "build", "score": 0.65}
  ]
}
```

#### POST /api/v1/analyze/summarize

Generate a summary of text.

**Request:**
```json
{
  "text": "Long text here...",
  "ratio": 0.2,
  "method": "extractive"
}
```

**Response:**
```json
{
  "summary": "Key points from the text...",
  "original_length": 5000,
  "summary_length": 150,
  "compression_ratio": 0.03
}
```

#### POST /api/v1/analyze/emotion

Detect emotions in audio/text.

**Request:**
```json
{
  "transcription_id": 123,
  "modality": "audio"  // or "text", "multimodal"
}
```

**Response:**
```json
{
  "emotions": {
    "happy": 0.65,
    "neutral": 0.25,
    "sad": 0.08,
    "angry": 0.02
  },
  "dominant": "happy",
  "confidence": 0.92
}
```

---

### Security & Biometrics

#### POST /api/v1/security/voice/enroll

Enroll voice for biometric verification.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `voice_samples[]`: 3-5 voice samples (5-10 seconds each)

**Response:**
```json
{
  "enrollment_id": "env_abc123",
  "status": "active",
  "voiceprint_created": true
}
```

#### POST /api/v1/security/voice/verify

Verify voice against enrolled voiceprint.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `voice_sample`: Voice sample to verify
  - `enrollment_id": "env_abc123"

**Response:**
```json
{
  "match": true,
  "confidence": 0.94,
  "score": 0.87,
  "threshold": 0.75
}
```

#### POST /api/v1/security/deepfake/detect

Detect synthetic or manipulated audio.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:**
  - `audio`: Audio file to analyze

**Response:**
```json
{
  "is_fake": false,
  "confidence": 0.98,
  "model_scores": {
    "aasist": 0.02,
    "rawnet3": 0.01
  },
  "indicators": []
}
```

---

## Error Handling

### Error Response Format

All errors follow this format:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid request parameters",
    "details": {
      "field": "language",
      "issue": "Unsupported language code"
    },
    "timestamp": "2026-02-13T10:30:00Z",
    "request_id": "req_abc123"
  }
}
```

### Common Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `AUTHENTICATION_ERROR` | 401 | Invalid or missing token |
| `AUTHORIZATION_ERROR` | 403 | Insufficient permissions |
| `NOT_FOUND` | 404 | Resource doesn't exist |
| `VALIDATION_ERROR` | 422 | Invalid request data |
| `RATE_LIMIT_EXCEEDED` | 429 | Too many requests |
| `INTERNAL_ERROR` | 500 | Server error |
| `SERVICE_UNAVAILABLE` | 503 | Service temporarily down |

---

## Rate Limiting

Rate limits are applied per API key:

| Endpoint Type | Limit | Window |
|--------------|-------|--------|
| Authentication | 5 | per minute |
| STT Upload | 10 | per minute |
| TTS Synthesis | 30 | per minute |
| Analysis | 60 | per minute |
| All Others | 100 | per minute |

**Rate Limit Headers:**
```http
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1707820800
```

---

## SDK Examples

### Python

```python
import requests

# Upload and transcribe
url = "http://localhost:8000/api/v1/stt/upload"
headers = {"Authorization": "Bearer YOUR_TOKEN"}
files = {"file": open("audio.mp3", "rb")}
data = {"language": "en", "enable_diarization": True}

response = requests.post(url, headers=headers, files=files, data=data)
transcript = response.json()
print(f"Text: {transcript['text']}")
```

### JavaScript

```javascript
// WebSocket streaming
const ws = new WebSocket('ws://localhost:8000/ws/transcribe');

ws.onopen = () => {
  ws.send(JSON.stringify({
    type: 'start',
    config: { language: 'en-US' }
  }));
};

ws.onmessage = (event) => {
  const result = JSON.parse(event.data);
  console.log(result.text);
};
```

### cURL

```bash
# Upload audio
curl -X POST http://localhost:8000/api/v1/stt/upload \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@audio.mp3" \
  -F "language=en"
```

---

## OpenAPI Specification

Interactive API documentation is available at:

**Development:** http://localhost:8000/docs  
**Production:** https://api.voiceforge.example.com/docs

---

*Last Updated: February 2026 | API Version 1.0*
