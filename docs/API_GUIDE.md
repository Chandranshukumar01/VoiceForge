# VoiceForge API Guide

## Base URL
```
Local: http://localhost:8000
Production: https://your-domain.com
```

## Authentication

```bash
# API Key in header
curl -H "X-API-Key: your-key" http://localhost:8000/api/v1/status
```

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

### Text-to-Speech

**POST** `/api/v1/tts/synthesize` 

```bash
curl -X POST "http://localhost:8000/api/v1/tts/synthesize" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Hello world",
    "voice": "af_bella",
    "speed": 1.0
  }' \
  --output output.mp3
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

## WebSocket Streaming

Real-time transcription with lowest latency:

```python
import asyncio
import websockets
import json

async def stream_transcription():
    uri = "ws://localhost:8000/api/v1/ws/transcribe"
    async with websockets.connect(uri) as websocket:
        # Send audio chunks
        with open("audio.mp3", "rb") as f:
            while chunk := f.read(4096):
                await websocket.send(chunk)
        
        # Receive results
        async for message in websocket:
            data = json.loads(message)
            print(f"{data['speaker']}: {data['text']}")
```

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
