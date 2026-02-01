# Use NVIDIA CUDA base for GPU support on HF ZeroGPU
FROM nvidia/cuda:12.1.0-base-ubuntu22.04

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    DEBIAN_FRONTEND=noninteractive

# Install system dependencies
RUN apt-get update && apt-get install -y \
    python3-pip \
    python3-dev \
    ffmpeg \
    libavformat-dev libavcodec-dev libavdevice-dev libavutil-dev libswscale-dev libswresample-dev libavfilter-dev \
    libsndfile1 \
    build-essential pkg-config \
    git \
    supervisor \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements and install
COPY deploy/huggingface/requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt

# Copy the rest of the application
COPY . .

# Create directory for weights and logs
RUN mkdir -p backend/app/models/weights /var/log/supervisor

# Copy supervisor config
COPY deploy/huggingface/supervisord.conf /etc/supervisor/conf.d/supervisord.conf

# Expose ports (HF expects the app on 7860)
EXPOSE 7860

# Run supervisor to start both backend and frontend
CMD ["/usr/bin/supervisord", "-c", "/etc/supervisor/conf.d/supervisord.conf"]
