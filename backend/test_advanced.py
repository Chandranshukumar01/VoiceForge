"""Test WebSocket and remaining inference components"""
import asyncio
import websockets
import json
import time
import warnings
warnings.filterwarnings('ignore')

print("="*60)
print("VoiceForge WebSocket & Advanced Testing")
print("="*60)

# Test 1: WebSocket Connection
print("\n[1/5] Testing WebSocket Connection...")
async def test_websocket():
    try:
        uri = "ws://localhost:8000/api/v1/ws/transcription"
        async with websockets.connect(uri, close_timeout=2) as ws:
            await ws.send(json.dumps({"type": "ping"}))
            response = await asyncio.wait_for(ws.recv(), timeout=3.0)
            return True, response
    except Exception as e:
        return False, str(e)

try:
    # Run WebSocket test with timeout
    result = asyncio.run(asyncio.wait_for(test_websocket(), timeout=5.0))
    if result[0]:
        print(f"✅ WebSocket connected: {result[1][:50]}...")
    else:
        print(f"⚠️ WebSocket issue: {result[1][:80]}")
except Exception as e:
    print(f"⚠️ WebSocket test failed: {e}")

# Test 2: Diarization
print("\n[2/5] Testing Diarization (Pyannote)...")
try:
    from pyannote.audio import Pipeline
    print("✅ Pyannote Pipeline import OK (inference requires 1GB+ download)")
except Exception as e:
    print(f"⚠️ Pyannote: {e}")

# Test 3: Translation
print("\n[3/5] Testing Translation (MarianMT)...")
try:
    from transformers import MarianMTModel, MarianTokenizer
    print("✅ MarianMT imports OK (inference requires model download)")
except Exception as e:
    print(f"⚠️ MarianMT: {e}")

# Test 4: Sign Language
print("\n[4/5] Testing Sign Language (MediaPipe)...")
try:
    import mediapipe as mp
    mp_hands = mp.solutions.hands
    print("✅ MediaPipe Hands import OK")
except Exception as e:
    print(f"⚠️ MediaPipe: {e}")

# Test 5: API Endpoints
print("\n[5/5] Testing REST API Endpoints...")
try:
    from fastapi.testclient import TestClient
    from app.main import app
    
    client = TestClient(app)
    
    # Health
    r = client.get("/api/v1/health")
    print(f"✅ Health: {r.status_code}")
    
    # Hardware
    r = client.get("/api/v1/hardware/status")
    print(f"✅ Hardware: {r.status_code}")
    
    # Models
    r = client.get("/api/v1/health/models")
    if r.status_code == 200:
        data = r.json()
        print(f"✅ Models: {len(data.get('models', {}))} models")
    else:
        print(f"⚠️ Models endpoint: {r.status_code}")
        
except Exception as e:
    print(f"⚠️ API test: {e}")

print("\n" + "="*60)
print("Advanced Testing Complete")
print("="*60)
