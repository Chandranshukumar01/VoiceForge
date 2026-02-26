import os
import subprocess
import sys

def run_tests():
    test_dir = "tests/unit"
    test_files = [f for f in os.listdir(test_dir) if f.startswith("test_") and f.endswith(".py")]
    
    results = []
    total_passed = 0
    total_failed = 0
    
    print(f"Starting granular test run for {len(test_files)} files...")
    
    for test_file in test_files:
        path = os.path.join(test_dir, test_file)
        print(f"Running {path}...", end=" ", flush=True)
        
        try:
            # Run pytest for this single file
            res = subprocess.run(
                ["pytest", path, "-v", "--no-header", "--no-summary", "-q"],
                capture_output=True,
                text=True,
                check=False
            )
            
            if res.returncode == 0:
                print("PASSED")
                results.append((test_file, "PASSED"))
                # Extract number of passed tests if possible, or just count file
                total_passed += 1
            else:
                print("FAILED")
                results.append((test_file, "FAILED", res.stdout + res.stderr))
                total_failed += 1
        except Exception as e:
            print(f"ERROR: {e}")
            results.append((test_file, "ERROR", str(e)))
            total_failed += 1
            
    print("\n--- FINAL AUDIT SUMMARY ---")
    print(f"Total Files: {len(test_files)}")
    print(f"Passed Files: {total_passed}")
    print(f"Failed/Error Files: {total_failed}")
    
    with open("audit_summary.txt", "w") as f:
        f.write(f"VoiceForge v5.0.0-SOTA Granular Audit Summary\n")
        f.write(f"Total Files: {len(test_files)}\n")
        f.write(f"Passed: {total_passed}\n")
        f.write(f"Failed: {total_failed}\n\n")
        for res in results:
            f.write(f"{res[0]}: {res[1]}\n")
            if len(res) > 2:
                f.write(f"Details:\n{res[2]}\n")

if __name__ == "__main__":
    run_tests()
