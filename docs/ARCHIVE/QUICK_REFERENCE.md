# ⚡ VoiceForge Quick Reference

**One-Stop Cheat Sheet for Developers & Deployers**

## 🏃 Quick Start Commands

| Action | Command |
|--------|---------|
| **Start Local (Docker)** | `docker-compose up` |
| **Start Backend** | `cd backend && uvicorn app.main:app --reload` |
| **Start Frontend** | `cd frontend && streamlit run streamlit_app.py` |
| **Run Tests** | `cd backend && pytest tests/` |
| **Security Scan** | `python backend/tests/security/security_tests.py` |

## 🔗 Key Documentation Links

| Resource | File Path |
|----------|-----------|
| **Feature Tour** | [WALKTHROUGH_FINAL.md](WALKTHROUGH_FINAL.md) |
| **Issue Log** | [ISSUE_RESOLUTION_LOG.md](ISSUE_RESOLUTION_LOG.md) |
| **Architecture** | [ARCHITECTURE.md](ARCHITECTURE.md) |
| **Delivery Audit** | [AUDIT_REPORT_HANDOVER.md](AUDIT_REPORT_HANDOVER.md) |
| **Project Plan** | [TASK_PHASE_18_19_FINAL.md](TASK_PHASE_18_19_FINAL.md) |

## 🔑 Key Configurations

-   **Port**: `7860` (Hugging Face / Frontend), `8000` (API)
-   **Env Vars**: `.env` (API Keys, DB URL)
-   **Docker**: `Dockerfile` (Root), `docker-compose.yml` (Root)

## 🐛 Troubleshooting

*   **Build Failures**: Check `ISSUE_RESOLUTION_LOG.md` for Docker/av fixes.
*   **Runtime Errors**: Ensure `.env` is populated.
*   **Latency**: Use `127.0.0.1` instead of `localhost` on Windows.

---
*Generated: 2026-02-01*
