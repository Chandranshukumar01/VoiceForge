"""
Gunicorn Production Configuration
Optimized for GTX 1060 6GB VRAM system
"""
import multiprocessing

# Server socket
bind = "0.0.0.0:8000"
backlog = 2048

# Worker processes - Conservative for 6GB GPU
# Each worker loads models (~1GB each), 2 workers = 2GB VRAM + overhead
workers = 2
worker_class = "uvicorn.workers.UvicornWorker"
worker_connections = 1000
timeout = 30
keepalive = 5

# Memory management
max_requests = 1000  # Restart workers to prevent memory leaks
max_requests_jitter = 50
graceful_timeout = 30

# Preload app to share model memory between workers
preload_app = True

# Logging
accesslog = "-"
errorlog = "-"
loglevel = "info"

# Process naming
proc_name = "voiceforge"

# Server mechanics
daemon = False
pidfile = "/tmp/voiceforge.pid"

# SSL (configure with your certificates)
# keyfile = "/path/to/key.pem"
# certfile = "/path/to/cert.pem"
