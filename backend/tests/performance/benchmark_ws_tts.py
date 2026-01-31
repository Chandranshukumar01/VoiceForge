"""
VoiceForge WebSocket TTS Benchmark
Tests ultra-low latency TTS streaming via WebSocket
"""

import asyncio
import websockets
import json
import time

WS_URL = "ws://127.0.0.1:8000/api/v1/ws/tts/benchmark-client"

async def benchmark_ws_tts():
    print("\n" + "="*60)
    print("🔊 VoiceForge WebSocket TTS Benchmark")
    print("="*60)
    
    test_texts = [
        "Hello world.",  # Short
        "Welcome to VoiceForge, the next generation speech platform.",  # Medium
        "This is a longer sentence that will test the streaming capabilities of our WebSocket-based text-to-speech system with multiple clauses and phrases.",  # Long
    ]
    
    results = []
    
    try:
        async with websockets.connect(WS_URL) as ws:
            print("\n✅ Connected to WebSocket TTS endpoint")
            
            for i, text in enumerate(test_texts):
                print(f"\n📊 Test {i+1}: '{text[:40]}...'")
                print("-" * 40)
                
                # Send request
                start_time = time.time()
                await ws.send(json.dumps({
                    "text": text,
                    "voice": "en-US-AriaNeural",
                    "rate": "+0%",
                    "pitch": "+0Hz"
                }))
                
                # Receive audio chunks
                first_chunk_time = None
                total_bytes = 0
                chunk_count = 0
                
                while True:
                    message = await ws.recv()
                    
                    if isinstance(message, bytes):
                        # Audio chunk
                        chunk_count += 1
                        total_bytes += len(message)
                        
                        if first_chunk_time is None:
                            first_chunk_time = time.time()
                            ttfb = (first_chunk_time - start_time) * 1000
                            print(f"   ⚡ TTFB: {ttfb:.0f}ms")
                    else:
                        # JSON completion message
                        data = json.loads(message)
                        if data.get("status") == "complete":
                            total_time = time.time() - start_time
                            print(f"   📦 Chunks: {chunk_count}")
                            print(f"   📊 Total Bytes: {total_bytes}")
                            print(f"   ⏱️ Total Time: {total_time*1000:.0f}ms")
                            
                            results.append({
                                "text_len": len(text),
                                "ttfb_ms": ttfb,
                                "total_ms": total_time * 1000,
                                "bytes": total_bytes,
                                "chunks": chunk_count
                            })
                            break
                        elif "error" in data:
                            print(f"   ❌ Error: {data['error']}")
                            break
            
            # Summary
            print("\n" + "="*60)
            print("📈 WEBSOCKET TTS BENCHMARK SUMMARY")
            print("="*60)
            
            if results:
                avg_ttfb = sum(r["ttfb_ms"] for r in results) / len(results)
                min_ttfb = min(r["ttfb_ms"] for r in results)
                max_ttfb = max(r["ttfb_ms"] for r in results)
                
                print(f"\n| Metric | Value |")
                print(f"|--------|-------|")
                print(f"| Avg TTFB | {avg_ttfb:.0f}ms |")
                print(f"| Min TTFB | {min_ttfb:.0f}ms |")
                print(f"| Max TTFB | {max_ttfb:.0f}ms |")
                print(f"| Target | <500ms |")
                
                if avg_ttfb < 500:
                    print(f"\n✅ SUCCESS: Average TTFB {avg_ttfb:.0f}ms < 500ms target!")
                else:
                    print(f"\n⚠️ TTFB {avg_ttfb:.0f}ms exceeds 500ms target")
            
    except Exception as e:
        print(f"\n❌ Connection Error: {e}")
        print("   Make sure the server is running with WebSocket support")
    
    print("\n" + "="*60)
    print("🏁 Benchmark Complete")
    print("="*60)

if __name__ == "__main__":
    asyncio.run(benchmark_ws_tts())
