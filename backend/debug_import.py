import sys
import os

# Add current dir to path
sys.path.append(os.getcwd())

print(f"PYTHONPATH: {sys.path}")

try:
    print("Attempting to import app.main...")
    from app.main import app
    print("✅ Success!")
except Exception as e:
    print(f"❌ Failed: {e}")
    import traceback
    traceback.print_exc()
