# Alembic Migration Setup Guide

## Initialization

Alembic migrations are not yet initialized. To set up database migrations:

### Step 1: Initialize Alembic

```bash
cd backend
alembic init alembic
```

### Step 2: Configure `alembic/env.py`

Update `alembic/env.py` to include:

```python
from app.db.session import Base
from app.models import User, ApiKey, Transcript, EmotionConvNeXt  # Import all models

# Set target metadata
target_metadata = Base.metadata

# Import all models so Alembic can detect them
# This is critical - Alembic won't detect model changes without imports
```

### Step 3: Configure `alembic.ini`

Update the `sqlalchemy.url` in `alembic.ini` to read from environment:

```ini
# Use environment variable instead of hardcoded URL
# sqlalchemy.url = driver://user:pass@localhost/dbname
```

Then in `alembic/env.py`, add:

```python
from app.core.config import get_settings
settings = get_settings()

# Set the database URL from config
config.set_main_option("sqlalchemy.url", settings.database_url)
```

### Step 4: Create Initial Migration

```bash
# Generate migration from current models
alembic revision --autogenerate -m "Initial migration"

# Apply migration
alembic upgrade head
```

### Step 5: Update start.sh

The `start.sh` script already includes `alembic upgrade head`, so migrations will run automatically on startup once Alembic is initialized.

## Important Notes

- **Model Imports**: All models must be imported in `alembic/env.py` or Alembic won't detect them
- **Database URL**: Always read from environment/config, never hardcode
- **Migration Order**: Run migrations before starting the application
- **Production**: Use `alembic upgrade head` in deployment pipeline

## Troubleshooting

If you see "Target database is not up to date":
- Run `alembic upgrade head` manually
- Check that all models are imported in `alembic/env.py`

If autogenerate doesn't detect changes:
- Ensure models are imported in `alembic/env.py`
- Check that `target_metadata = Base.metadata` is set correctly
