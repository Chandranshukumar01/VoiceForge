"""
VoiceForge Performance Benchmark Script
Measures actual TTS and STT performance on your hardware
"""

import time
import requests
import base64
import os

def run_benchmark():
    print("=== VoiceForge Performance Benchmark ===")
    print()
    
    # Test TTS
    print("Step 1: Testing TTS (~80 words)...")
    tts_text = """
    Hello and welcome to this benchmark test. We are testing the speech to text capabilities 
    of the VoiceForge system. This audio clip is approximately thirty seconds long and contains 
    natural speech patterns that will help us measure transcription accuracy and speed.
    The quick brown fox jumps over the lazy dog. This sentence contains every letter of the alphabet.
    Testing one two three four five six seven eight nine ten.
    """
    
    start = time.time()
    response = requests.post(
        "http://localhost:8000/api/v1/tts/synthesize",
        json={"text": tts_text.strip(), "voice": "en-US-GuyNeural"}
    )
    tts_time = time.time() - start
    print(f"TTS Generation Time: {tts_time:.2f}s")
    
    if response.status_code != 200:
        print(f"TTS failed: {response.status_code}")
        return
    
    # Save audio
    data = response.json()
    audio_bytes = base64.b64decode(data["audio_content"])
    with open("benchmark_test.mp3", "wb") as f:
        f.write(audio_bytes)
    audio_size = len(audio_bytes)
    print(f"Audio saved: {audio_size} bytes")
    
    # Test STT
    print()
    print("Step 2: Testing STT transcription...")
    with open("benchmark_test.mp3", "rb") as f:
        start = time.time()
        stt_response = requests.post(
            "http://localhost:8000/api/v1/stt/upload",
            files={"file": ("benchmark_test.mp3", f, "audio/mpeg")},
            data={"language": "en-US"}
        )
        stt_time = time.time() - start
    
    print(f"STT Transcription Time: {stt_time:.2f}s")
    print(f"STT Status: {stt_response.status_code}")
    
    if stt_response.status_code == 200:
        result = stt_response.json()
        text = result.get("text", "")
        word_count = result.get("word_count", len(text.split()))
        print(f"Transcribed Words: {word_count}")
        print(f"Text preview: {text[:100]}...")
    else:
        print(f"STT Error: {stt_response.text[:200]}")
    
    # Clean up
    os.remove("benchmark_test.mp3")
    
    print()
    print("=== Results Summary ===")
    print(f"TTS (~80 words): {tts_time:.2f}s")
    print(f"STT (~80 words): {stt_time:.2f}s")
    print()
    print("=== Benchmark Complete ===")

if __name__ == "__main__":
    run_benchmark()
