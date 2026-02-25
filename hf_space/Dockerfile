FROM python:3.12-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV VOICEFORGE_TIER=small
ENV HF_HOME=/tmp/huggingface
ENV TRANSFORMERS_CACHE=/tmp/transformers
ENV TORCH_HOME=/tmp/torch

# Install system dependencies (wget needed for model baking)
RUN apt-get update && apt-get install -y \
    ffmpeg \
    libsndfile1 \
    git \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Expert: Model Baking - Pre-download SOTA models during build
# This bypasses Git LFS limits and eliminates cold-boot download latency
RUN mkdir -p /app/models/whisper

# 1. Kokoro ONNX + Voices
RUN wget -q https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files/kokoro-v0.19.onnx -O /app/kokoro-v0.19.onnx
RUN wget -q https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files/voices.json -O /app/voices.json

# 2. Whisper SOTA Models (CT2 format for faster-whisper)
# Pre-load Tiny/Base for the Cascade and Turbo for the Fallback
# Note: Using public hub URLs for reliable fetching
RUN wget -q https://huggingface.co/Systran/faster-whisper-tiny/resolve/main/model.bin -O /app/models/whisper/tiny_model.bin || true
RUN wget -q https://huggingface.co/Systran/faster-whisper-base/resolve/main/model.bin -O /app/models/whisper/base_model.bin || true

# Copy requirements first for better caching
COPY hf_space/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend core modules needed for tier config
COPY backend/app ./app

# Copy application code from hf_space
COPY hf_space/. .

# Set environment variables for Gradio
ENV GRADIO_SERVER_NAME="0.0.0.0"
ENV GRADIO_SERVER_PORT=7860

EXPOSE 7860

CMD ["python", "app.py"]
