"""Test WebSocket connection to VoiceForge"""
import asyncio
import websockets
import json

async def test_websocket():
    uri = "ws://localhost:8000/api/v1/ws/transcription/test-client"
    try:
        async with websockets.connect(uri, close_timeout=5) as websocket:
            # Wait for ready message
            response = await asyncio.wait_for(websocket.recv(), timeout=5.0)
            data = json.loads(response)
            print(f"✅ WebSocket connected!")
            print(f"   Response: {data}")
            return True
    except Exception as e:
        print(f"⚠️ WebSocket: {e}")
        return False

if __name__ == "__main__":
    result = asyncio.run(test_websocket())
    print(f"\nWebSocket Status: {'✅ Working' if result else '⚠️ Issues found'}")
