# VoiceForge v5.0.0 API Specification (Expert)

This document provides the formal OpenAPI v3.1 and gRPC definitions for the VoiceForge v5.0.0 Multimodal AI platform.

## 📡 gRPC Service Definition
```proto
service InferenceService {
  rpc process_audio (AudioRequest) returns (InferenceResponse) {}
  rpc process_multimodal (MultimodalRequest) returns (InferenceResponse) {}
}
```

## 🌐 REST API Endpoints (v2)

### 1. Multimodal Infusion
**POST** `/api/v2/multimodal/fuse`
- **Description**: SOTA Attention-Based Intermediate Fusion.
- **Payload**:
  ```json
  {
    "audio_buffer_id": "shm_task_123",
    "video_buffer_id": "shm_task_456",
    "stt_context": "Partial transcript...",
    "enable_attention_mask": true
  }
  ```
- **Response**:
  ```json
  {
    "fused_transcript": "Corrected text via Lip-Reading",
    "confidence": 0.94,
    "modalities_used": ["audio", "visual"],
    "attention_weights": {"lip_reading": 0.8, "audio": 0.2}
  }
  ```

### 2. Speculative TTS
**POST** `/api/v2/tts/speculative`
- **Description**: Sub-100ms TTFB synthesis using Draft/Target heads.
- **Payload**:
  ```json
  {
    "text": "Hello SOTA world",
    "draft_model": "kokoro-8M",
    "target_model": "kokoro-82M",
    "gamma": 4
  }
  ```

## 🛡️ Security Standards
- **Endpoint Protection**: JWT + API-Key dual authentication.
- **Input Sanitization**: context-aware sanitization for visual prompt tracks.
- **Rate Limiting**: 100 req/min (Authenticated Tier).

## 🤖 AI-Readable Metadata
- **`x-ai-capability`**: `multimodal_translation_realtime`
- **`x-sota-year`**: `2026`
- **`x-latency-class`**: `ultra_low_ms`
