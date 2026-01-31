"""
Manual Verification for Auth
Bypasses pytest to isolate environment issues.
"""
import sys
import os
# Ensure backend is in path
sys.path.append(os.getcwd())

# Set env vars BEFORE importing app
os.environ["DATABASE_URL"] = "sqlite:///./verify_auth.db"

from fastapi.testclient import TestClient
from app.main import app
from app.models import Base, engine, User, SessionLocal
from app.core.security import get_password_hash

# Init DB
Base.metadata.create_all(bind=engine)

client = TestClient(app)

def verify_auth():
    print("--- Starting Auth Verification ---")
    
    # 1. Register
    email = "manual_test@example.com"
    pwd = "password123"
    
    # Cleanup previous run
    db = SessionLocal()
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        db.delete(existing)
        db.commit()
    db.close()
    
    print("1. Testing Registration...")
    res = client.post("/api/v1/auth/register", json={
        "email": email,
        "password": pwd,
        "full_name": "Manual Tester"
    })
    if res.status_code != 200:
        print(f"FAILED Register: {res.text}")
        return False
    print("   Register OK")
    
    # 2. Login
    print("2. Testing Login...")
    res = client.post("/api/v1/auth/login", data={
        "username": email,
        "password": pwd
    })
    if res.status_code != 200:
        print(f"FAILED Login: {res.text}")
        return False
    token = res.json()["access_token"]
    print("   Login OK (Token acquired)")
    
    # 3. Create API Key
    print("3. Testing API Key Creation...")
    res = client.post("/api/v1/auth/api-keys", 
                      headers={"Authorization": f"Bearer {token}"},
                      json={"name": "Manual Key"})
    if res.status_code != 200:
        print(f"FAILED Create API Key: {res.text}")
        return False
    key = res.json()["key"]
    print(f"   API Key Created: {key}")
    
    print("--- ALL INITIAL CHECKS PASSED ---")
    return True

if __name__ == "__main__":
    success = verify_auth()
    sys.exit(0 if success else 1)
