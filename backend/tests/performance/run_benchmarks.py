import subprocess
import sys
import glob
import os

def run_benchmarks():
    """Run all benchmark scripts in the performance directory"""
    print("🚀 Starting VoiceForge Benchmarks...")
    
    # Get all benchmark files
    benchmark_files = glob.glob("tests/performance/benchmark*.py")
    
    if not benchmark_files:
        print("❌ No benchmark files found in tests/performance/")
        sys.exit(1)
        
    print(f"Found {len(benchmark_files)} benchmarks: {', '.join([os.path.basename(f) for f in benchmark_files])}")
    
    results = {}
    
    for bench_file in benchmark_files:
        bench_name = os.path.basename(bench_file)
        print(f"\nrunning {bench_name}...")
        try:
            # Run each benchmark
            output = subprocess.run(
                [sys.executable, bench_file], 
                capture_output=True, 
                text=True
            )
            
            if output.returncode == 0:
                print(f"✅ {bench_name} Completed")
                # We could parse stdout here for metrics if they followed a standard format
                results[bench_name] = "Passed"
            else:
                print(f"❌ {bench_name} Failed")
                print(output.stderr)
                results[bench_name] = "Failed"
                
        except Exception as e:
            print(f"⚠️ Error running {bench_name}: {e}")
            results[bench_name] = "Error"
            
    print("\n--- Benchmark Summary ---")
    for name, status in results.items():
        print(f"{name}: {status}")

if __name__ == "__main__":
    run_benchmarks()
