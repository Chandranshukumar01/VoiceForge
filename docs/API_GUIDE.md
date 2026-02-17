# VoiceForge API Guide (v1.0)

The VoiceForge API is a high-performance REST API built with FastAPI. It follows standard HTTP patterns and returns JSON responses.

## 🎤 Speech-to-Text (STT)

### `POST /api/v1/stt/upload`
Transcribe an uploaded audio file.
- **Form Data**:
  - `file`: Audio file (wav, mp3, etc.)
  - `language`: (Optional) ISO code
- **Response**:
  ```json
  {
    "status": "processing",
    "task_id": "uuid-...",
    "file_id": "uuid-..."
  }
  ```

### `GET /api/v1/stt/result/{transcript_id}`
Retrieve results of a transcription task.

## 🔊 Text-to-Speech (TTS)

### `POST /api/v1/tts/synthesize`
Synthesize text to audio.
- **Request Body**:
  ```json
  {
    "text": "Hello world",
    "voice": "af_bella",
    "speaking_rate": 1.0
  }
  ```
- **Response**: Returns base64 encoded WAV audio and metadata.

## 🌐 Universal Hub

### `POST /api/v1/s2s/process`
Speech-to-Speech translation pipeline.
- **Form Data**:
  - `file`: Source audio
  - `source_lang`: e.g., "en"
  - `target_lang`: e.g., "es"
- **Response**:
  ```json
  {
    "source_text": "Hello",
    "translated_text": "Hola",
    "audio_content": "base64..."
  }
  ```

## 📅 Meeting Intelligence

### `POST /api/v1/transcripts/meeting`
Full meeting pipeline: Diarization + STT + Summary.

## 🔒 Authentication

All protected endpoints require a JWT Bearer token.
- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`

## 📊 Monitoring
- Health: `GET /health`
- Readiness: `GET /health/ready`
- System Stats: `GET /health/system`
- Metrics: `/metrics` (Prometheus format)
