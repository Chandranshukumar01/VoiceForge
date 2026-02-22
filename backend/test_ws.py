import asyncio
import websockets

async def test():
    try:
        async with websockets.connect('ws://localhost:8000/api/v1/ws/transcription/test-client') as ws:
            print('Connected!')
            await ws.send('{"type": "ping", "timestamp": 123456}')
            response = await ws.recv()
            print(f'Received: {response}')
    except Exception as e:
        print(f'Error: {e}')

asyncio.run(test())
