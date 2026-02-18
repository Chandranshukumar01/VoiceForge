#!/bin/bash
# VoiceForge Python 3.12 Setup Script
# Run this to install all dependencies without mocking

echo "🚀 Setting up VoiceForge for Python 3.12..."
echo ""

# 1. Core AI/ML with CUDA (Windows)
echo "📦 Installing PyTorch with CUDA 12.1..."
pip install torch==2.3.1 torchaudio==2.3.1 --index-url https://download.pytorch.org/whl/cu121

# 2. Transformers & Whisper
echo "📦 Installing Transformers & Whisper..."
pip install transformers==4.42.4 faster-whisper==1.2.1 sentence-transformers==2.7.0

# 3. NLP Libraries (THESE WORK ON 3.12!) ⭐
echo "📦 Installing NLP libraries..."
pip install nltk==3.9.2 textblob==0.19.0 sumy==0.12.0

# 4. Download NLTK data (REQUIRED)
echo "📥 Downloading NLTK data..."
python -m nltk.downloader punkt averaged_perceptron_tagger

# 5. Audio Processing
echo "📦 Installing audio libraries..."
pip install pydub==0.25.1 librosa==0.10.1 soundfile==0.12.1 demucs==4.0.1

# 6. Web Framework (slowapi works on 3.12!) ⭐
echo "📦 Installing web framework..."
pip install fastapi==0.109.0 uvicorn==0.27.0 slowapi==0.1.9 python-multipart==0.0.6

# 7. Database & Cache
echo "📦 Installing database drivers..."
pip install sqlalchemy==2.0.0 psycopg2==2.9.9 redis==5.0.1 huey==2.6.0

# 8. AI/ML Additional
echo "📦 Installing additional AI/ML packages..."
pip install mediapipe==0.10.9 opencv-python-headless
pip install kokoro==0.9.4 edge-tts==6.1.9 ollama==0.1.6
pip install pyannote.audio==3.3.2 speechbrain==1.0.0

# 9. Data & Math
echo "📦 Installing data/math libraries..."
pip install numpy==1.24.0 scipy scikit-learn==1.3.2 networkx==3.0

# 10. Security & Utils
echo "📦 Installing security and utilities..."
pip install cryptography python-jose[cryptography]==3.3.0 passlib[argon2]==1.7.4
pip install bleach==6.0.0 python-json-logger==2.0.7 safetensors
pip install prometheus-fastapi-instrumentator==6.1.0 pydantic-settings

# 11. Testing
echo "📦 Installing test dependencies..."
pip install pytest==9.0.2 pytest-cov pytest-mock httpx

# 12. Frontend (Streamlit)
echo "📦 Installing frontend..."
pip install streamlit==1.31.0 streamlit-webrtc streamlit-mic-recorder
pip install streamlit-audiorecorder==0.0.4 plotly altair

echo ""
echo "✅ Installation complete!"
echo ""
echo "🧪 Run tests with:"
echo "   cd backend"
echo "   python -m pytest tests/unit/ -v"
echo ""
echo "🚀 Start the app with:"
echo "   cd backend"
echo "   uvicorn app.main:app --reload"
