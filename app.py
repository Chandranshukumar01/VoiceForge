import os
import sys
import subprocess

def main():
    print("🎙️ VoiceForge Universal v4.0")
    print("=" * 40)
    print()
    print("📍 Quick Start Commands:")
    print()
    print("  1️⃣  Start Backend API (FastAPI):")
    print("      cd backend && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload")
    print()
    print("  2️⃣  Start Web UI (Next.js):")
    print("      cd web && npm run dev")
    print()
    print("  📚 API Docs: http://localhost:8000/docs")
    print("  🌐 Web UI:   http://localhost:3000")
    print()
    print("=" * 40)
    
    # Auto-start both services
    import threading
    
    def start_backend():
        backend_path = os.path.join(os.path.dirname(__file__), "backend")
        subprocess.run([sys.executable, "-m", "uvicorn", "app.main:app", 
                       "--host", "0.0.0.0", "--port", "8000"], 
                      cwd=backend_path)
    
    print("🚀 Auto-starting services...")
    print("   (Press Ctrl+C to stop)")
    print()
    
    try:
        start_backend()
    except KeyboardInterrupt:
        print("\n🛑 Stopping...")

if __name__ == "__main__":
    main()
