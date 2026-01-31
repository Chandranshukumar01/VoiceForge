from celery import Celery
from ..core.config import get_settings

settings = get_settings()

# Use SQLite as broker for easy Windows setup (no Redis required)
celery_app = Celery(
    "voiceforge",
    broker="sqla+sqlite:///./voiceforge.db",
    backend="db+sqlite:///./voiceforge.db"
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)

celery_app.autodiscover_tasks(["app.workers.tasks"])
