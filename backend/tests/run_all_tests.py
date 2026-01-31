"""
VoiceForge - Master Test Runner
---------------------------------
Runs all test suites and generates comprehensive report:
- Unit tests
- Integration tests
- Performance benchmarks
- Security audits
- Code quality checks
"""

import subprocess
import sys
import os
from pathlib import Path
from datetime import datetime

def run_command(cmd: list, name: str) -> tuple[bool, str]:
    """Run a command and return success status and output"""
    print(f"\n{'='*60}")
    print(f"🔄 Running: {name}")
    print(f"{'='*60}")
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300
        )
        
        output = result.stdout + result.stderr
        success = result.returncode == 0
        
        if success:
            print(f"✅ {name}: PASSED")
        else:
            print(f"❌ {name}: FAILED")
            print(output[:500])  # Truncate output
        
        return success, output
        
    except subprocess.TimeoutExpired:
        print(f"⏰ {name}: TIMEOUT")
        return False, "Timeout"
    except Exception as e:
        print(f"⚠️ {name}: ERROR - {e}")
        return False, str(e)

def run_all_tests():
    """Run all test suites"""
    print("=" * 60)
    print("🚀 VoiceForge Master Test Runner")
    print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    results = {}
    
    # 1. Unit Tests
    success, output = run_command(
        [sys.executable, "-m", "pytest", "tests/unit", "-v", "--tb=short"],
        "Unit Tests"
    )
    results["unit_tests"] = success
    
    # 2. Integration Tests
    success, output = run_command(
        [sys.executable, "-m", "pytest", "tests/integration", "-v", "--tb=short"],
        "Integration Tests"
    )
    results["integration_tests"] = success
    
    # 3. Code Quality Analysis
    success, output = run_command(
        [sys.executable, "tests/quality/analyze_codebase.py", "--path", "app"],
        "Code Quality Analysis"
    )
    results["code_quality"] = success
    
    # 4. Syntax Check
    success, output = run_command(
        [sys.executable, "tests/quality/check_syntax.py", "--path", "app"],
        "Syntax & Import Check"
    )
    results["syntax_check"] = success
    
    # 5. Security Audit
    success, output = run_command(
        [sys.executable, "tests/security/run_audit.py"],
        "Security Audit"
    )
    results["security_audit"] = success
    
    # 6. Coverage Tracking
    success, output = run_command(
        [sys.executable, "tests/quality/coverage_tracker.py", "--app", "app", "--tests", "tests"],
        "Coverage Tracker"
    )
    results["coverage"] = success
    
    # --- Summary ---
    print("\n" + "=" * 60)
    print("📊 FINAL SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, success in results.items():
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"  {status} - {test_name.replace('_', ' ').title()}")
    
    print(f"\n  Total: {passed}/{total} passed")
    
    # Overall status
    if passed == total:
        print("\n🎉 ALL TESTS PASSED!")
        return 0
    elif passed >= total * 0.7:
        print("\n⚠️ MOSTLY PASSING (some issues)")
        return 1
    else:
        print("\n❌ TESTS FAILING (needs attention)")
        return 2

if __name__ == "__main__":
    sys.exit(run_all_tests())
