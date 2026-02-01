---
description: how to run the VoiceForge project after cloning from GitHub
---

// turbo-all
1. Clone the repository:
   `git clone https://github.com/lordofgamingfake-web/VoiceForge.git`
2. Navigate to the project:
   `cd VoiceForge`
3. Set up the Python virtual environment:
   `python -m venv .venv`
4. Activate the environment (Windows):
   `.\.venv\Scripts\activate`
5. Install backend dependencies:
   `pip install -r backend/requirements.txt`
6. Run the backend server:
   `uvicorn app.main:app --app-dir backend --reload`
7. (Optional) Run via Docker:
   `docker-compose up --build`
