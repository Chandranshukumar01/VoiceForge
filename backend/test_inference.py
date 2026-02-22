"""Test STT and TTS inference on CUDA"""
import torch
import time
import warnings
warnings.filterwarnings('ignore')

print("="*60)
print("VoiceForge Inference Testing")
print("="*60)

# Test 1: STT Inference
print("\n[1/4] Testing STT Inference...")
try:
    from faster_whisper import WhisperModel
    print("Loading Whisper model (base) on CUDA...")
    model = WhisperModel('base', device='cuda', compute_type='int8')
    print(f"✅ Whisper loaded on {torch.cuda.get_device_name(0)}")
    
    # Transcribe
    print("Transcribing test_audio.wav...")
    start = time.time()
    segments, info = model.transcribe('test_audio.wav', beam_size=5)
    text = ' '.join([s.text for s in segments])
    elapsed = time.time() - start
    print(f"✅ STT completed in {elapsed:.2f}s")
    print(f"   Detected: {info.language} ({info.language_probability:.1%})")
    print(f"   Text: '{text[:50]}...' " if len(text) > 50 else f"   Text: '{text}'")
except Exception as e:
    print(f"❌ STT failed: {e}")

# Test 2: TTS Inference
print("\n[2/4] Testing TTS Inference...")
try:
    import kokoro
    from kokoro import KPipeline
    print("Loading Kokoro TTS...")
    pipeline = KPipeline(lang_code='a')
    print("✅ Kokoro loaded")
    
    # Generate
    print("Synthesizing 'Hello world'...")
    start = time.time()
    generator = pipeline('Hello world, this is VoiceForge speaking.', voice='af_bella')
    # Just iterate to generate (don't save)
    for i, (gs, ps, audio) in enumerate(generator):
        pass
    elapsed = time.time() - start
    print(f"✅ TTS completed in {elapsed:.2f}s")
except Exception as e:
    print(f"❌ TTS failed: {e}")

# Test 3: GPU Memory
print("\n[3/4] GPU Memory Status...")
try:
    allocated = torch.cuda.memory_allocated() / 1e9
    reserved = torch.cuda.memory_reserved() / 1e9
    print(f"✅ VRAM Allocated: {allocated:.2f} GB")
    print(f"✅ VRAM Reserved: {reserved:.2f} GB")
except Exception as e:
    print(f"❌ GPU memory check failed: {e}")

# Test 4: Ollama Connection
print("\n[4/4] Testing Ollama LLM Connection...")
try:
    import urllib.request
    import socket
    socket.setdefaulttimeout(2)
    try:
        urllib.request.urlopen('http://localhost:11434/api/tags')
        print("✅ Ollama running on localhost:11434")
    except:
        print("⚠️ Ollama not running (expected if not installed)")
except Exception as e:
    print(f"⚠️ Ollama check failed: {e}")

print("\n" + "="*60)
print("Inference Testing Complete")
print("="*60)
