# 2. Use Poetry for Dependency Management

Date: 2026-01-31

## Status

Accepted

## Context

The project previously relied on `pip` and `requirements.txt` for dependency management. This approach led to several issues:
1.  **Dependency Hell**: Conflicting version constraints (e.g., `numpy<2` vs `torch` requirements) caused frequent build failures.
2.  **Long Build Times**: Docker builds would spend 30+ minutes resolving conflicts or fail entirely.
3.  **Reproducibility**: `requirements.txt` did not lock transitive dependencies effectively, leading to "it works on my machine" issues.
4.  **Dev/Prod Separation**: Managing development dependencies (like `pytest`, `locust`) separately was cumbersome.

## Decision

We have decided to migrate from `pip`/`requirements.txt` to **Poetry**.

Poetry provides:
- **Deterministic Builds**: `poetry.lock` ensures that the exact same versions of all dependencies (direct and transitive) are installed everywhere.
- **Dependency Resolution**: A robust resolver that identifies conflicts before installation.
- **Project Configuration**: Centralized configuration in `pyproject.toml` (replacing `setup.py`, `requirements.txt`, etc.).
- **Virtual Environment Management**: Automatic creation and management of virtual environments.

## Consequences

### Positive
- **Faster Builds**: Docker builds are significantly faster (~5 mins vs 30+ mins) and more reliable due to pre-resolved lockfiles.
- **Strict Constraints**: We can enforce critical pins (e.g., `numpy==1.26.4`) while allowing flexibility elsewhere.
- **simplified Workflow**: Single tool for dependency management, packaging, and publishing.

### Negative
- **Learning Curve**: Developers need to learn Poetry commands (`poetry add`, `poetry install`) instead of standard pip.
- **Docker Complexity**: The `Dockerfile` requires slight modification to install Poetry and configure it for container environments.
- **Windows Issues**: Installing specialized packages (like `melotts`) on Windows usage might require additional setup steps compared to pre-built wheels, though Poetry generally handles this well.

## Implementation Status

- [x] `pyproject.toml` created with strict pins.
- [x] `poetry.lock` generated.
- [x] `Dockerfile` updated to use Poetry.
- [x] Documentation updated.
