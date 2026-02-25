# VoiceForge API Guide

## Base URL
```
Local: http://localhost:8000
Production: https://your-domain.com
```

## Authentication

API uses JWT token-based authentication passed via query parameter for WebSocket connections:

```bash
# API Key in header (HTTP endpoints)
curl -H "X-API-Key: your-key" http://localhost:8000/api/v1/status

# JWT Token in query parameter (WebSocket)
ws://localhost:8000/api/v1/ws/transcription/{client_id}?token=your-jwt-token
```

**Debug Mode:** When `DEBUG=true` in environment, WebSocket connections work without authentication.

## Endpoints

### Speech-to-Text

**POST** `/api/v1/stt/transcribe` 

```bash
curl -X POST "http://localhost:8000/api/v1/stt/transcribe" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@audio.mp3" \
  -F "language=en" \
  -F "diarize=true"
```

**Response:**
```json
{
  "transcript": "The budget is 2.5 million...",
  "confidence": 0.94,
  "segments": [
    {
      "speaker": "Speaker 1",
      "text": "The budget is 2.5 million",
      "start": 0.0,
      "end": 3.5,
      "confidence": 0.94,
      "alternatives": [...]
    }
  ],
  "processing_time": 0.3
}
```

### Text-to-Speech (SSD Enabled)

**POST** `/api/v1/tts/synthesize` 

```bash
curl -X POST "http://localhost:8000/api/v1/tts/synthesize" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Hello world",
    "voice": "af_bella",
    "speed": 1.0,
    "use_ssd": true
  }' \
  --output output.mp3
```

### Singing Voice Synthesis (SVS)

**POST** `/api/v1/singing/synthesize`

```bash
curl -X POST "http://localhost:8000/api/v1/singing/synthesize" \
  -H "Content-Type: application/json" \
  -d '{
    "lyrics": "Singing in the rain",
    "voice_hash": "user_voice_123",
    "midi_data": {"pitch": [220, 230, 220]}
  }'
```

### Voice Agent (Jarvis)

**WebSocket** `/api/v1/ws/agent` 

```javascript
const ws = new WebSocket('ws://localhost:8000/api/v1/ws/agent');

ws.onopen = () => {
  ws.send(JSON.stringify({
    type: 'start',
    config: {
      stt_model: 'whisper-large-v3',
      llm_model: 'llama3.2:3b',
      tts_voice: 'af_bella'
    }
  }));
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log(data.transcript);  // Real-time transcription
  console.log(data.response);     // AI response
};
```

### Meeting Intelligence

**POST** `/api/v1/meeting/analyze` 

```bash
curl -X POST "http://localhost:8000/api/v1/meeting/analyze" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@meeting.mp3" \
  -F "extract_action_items=true" \
  -F "generate_summary=true"
```

**Response:**
```json
{
  "transcript": {...},
  "summary": "Meeting covered Q3 budget...",
  "action_items": [
    {
      "task": "Prepare budget report",
      "assignee": "Sarah",
      "deadline": "2024-03-01",
      "confidence": 0.89
    }
  ],
  "sentiment_analysis": {...}
}
```

### WebSocket Transcription

**WebSocket** `/api/v1/ws/transcription/{client_id}`

Real-time streaming transcription with authentication via query parameter:

```python
import asyncio
import websockets
import json

async def stream_transcription():
    client_id = "mobile-user-123"
    token = "your-jwt-token"  # Optional in debug mode
    uri = f"ws://localhost:8000/api/v1/ws/transcription/{client_id}?token={token}"
    
    async with websockets.connect(uri) as websocket:
        # Wait for ready message
        response = await websocket.recv()
        data = json.loads(response)
        print(f"Status: {data['status']}")  # 'connected'
        
        # Send audio chunks (base64 encoded)
        with open("audio.mp3", "rb") as f:
            import base64
            while chunk := f.read(4096):
                await websocket.send(json.dumps({
                    "type": "audio",
                    "data": base64.b64encode(chunk).decode()
                }))
        
        # Receive results
        async for message in websocket:
            data = json.loads(message)
            if data.get('type') == 'transcription':
                print(f"Transcript: {data['text']}")
            elif data.get('type') == 'progress':
                print(f"Progress: {data.get('progress', 0)}%")
```

**Response Types:**
- `ready`: Connection established
- `progress`: Transcription progress (0-100%)
- `transcription`: Final transcript with text and metadata
- `error`: Error message if transcription fails

## Error Codes

| Code | Meaning | Resolution |
|------|---------|------------|
| 400 | Bad Request | Check request format |
| 401 | Unauthorized | Invalid API key |
| 429 | Rate Limited | Slow down requests |
| 500 | Server Error | Check server logs |

## Rate Limits

- Authenticated: 100 requests/minute
- Anonymous: 10 requests/minute
