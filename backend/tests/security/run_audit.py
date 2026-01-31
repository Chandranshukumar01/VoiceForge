import subprocess
import sys

def run_security_audit():
    """Run Bandit security analysis on the backend code"""
    print("🔒 Starting VoiceForge Security Audit...")
    
    try:
        # Run bandit recursively on app/ directory
        # -r: recursive
        # -ll: log level (only show medium/high severity)
        result = subprocess.run(
            ["bandit", "-r", "app", "-ll"], 
            capture_output=True, 
            text=True
        )
        
        print(result.stdout)
        
        if result.returncode == 0:
            print("✅ Security Audit Passed: No issues found.")
            sys.exit(0)
        else:
            print("❌ Security Issues Found!")
            sys.exit(1)
            
    except FileNotFoundError:
        print("❌ Bandit not found. Please install it: pip install bandit")
        sys.exit(1)

if __name__ == "__main__":
    run_security_audit()
