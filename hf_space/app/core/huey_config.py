from huey import RedisHuey
from app.core.config import get_settings

settings = get_settings()

# Extract host and port from redis_url
# Default: redis://valkey:6379/0
redis_host = "valkey"
redis_port = 6379

huey = RedisHuey('voiceforge', host=redis_host, port=redis_port)
