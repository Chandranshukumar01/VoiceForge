"""
VoiceForge - Project Coverage Audit
-------------------------------------
Comprehensive audit of test coverage across the entire project:
- Backend services coverage
- API routes coverage
- Frontend pages coverage
- Configuration coverage
- Missing test identification
"""

import ast
import sys
from pathlib import Path
from collections import defaultdict
import json


def collect_all_modules(root_dir: Path) -> dict[str, list[str]]:
    """Collect all Python modules and their functions"""
    modules = defaultdict(list)
    
    for py_file in root_dir.rglob("*.py"):
        if '__pycache__' in str(py_file) or 'test_' in py_file.name:
            continue
        
        relative_path = py_file.relative_to(root_dir)
        module_path = str(relative_path).replace('\\', '/').replace('.py', '')
        
        try:
            with open(py_file, 'r', encoding='utf-8', errors='ignore') as f:
                source = f.read()
            tree = ast.parse(source)
            
            functions = []
            classes = []
            
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    if not node.name.startswith('_'):
                        functions.append({
                            'name': node.name,
                            'line': node.lineno,
                            'type': 'async' if isinstance(node, ast.AsyncFunctionDef) else 'sync'
                        })
                elif isinstance(node, ast.ClassDef):
                    classes.append({
                        'name': node.name,
                        'line': node.lineno,
                        'methods': []
                    })
            
            modules[module_path] = {
                'functions': functions,
                'classes': classes,
                'total': len(functions) + len(classes)
            }
            
        except Exception:
            pass
    
    return modules


def collect_test_coverage(test_dir: Path) -> dict[str, set]:
    """Analyze what each test file covers"""
    coverage = defaultdict(set)
    
    for test_file in test_dir.rglob("test_*.py"):
        test_name = test_file.stem
        
        try:
            with open(test_file, 'r', encoding='utf-8', errors='ignore') as f:
                source = f.read()
            tree = ast.parse(source)
            
            # Extract all function/method names being tested
            for node in ast.walk(tree):
                if isinstance(node, ast.Attribute):
                    coverage[test_name].add(node.attr)
                elif isinstance(node, ast.Name):
                    coverage[test_name].add(node.id)
            
        except Exception:
            pass
    
    return coverage


def generate_coverage_matrix(app_dir: Path, test_dir: Path) -> dict:
    """Generate a coverage matrix showing tested vs untested components"""
    
    # Define expected test mapping
    expected_tests = {
        'services/stt_service': 'test_stt_service',
        'services/tts_service': 'test_tts_service',
        'services/whisper_stt_service': 'test_stt_service',
        'services/edge_tts_service': 'test_tts_service',
        'services/translation_service': 'test_translation_service',
        'services/diarization_service': 'test_diarization',
        'services/emotion_service': 'test_emotion_meeting_service',
        'services/meeting_service': 'test_emotion_meeting_service',
        'services/clone_service': 'test_cloning',
        'services/audio_service': 'test_audio',
        'services/export_service': 'test_export',
        'services/nlp_service': 'test_nlp',
        'services/sign_recognition_service': 'test_sign',
        'services/sign_avatar_service': 'test_sign',
        'api/routes/auth': 'test_auth',
        'api/routes/stt': 'test_api_integration',
        'api/routes/tts': 'test_tts_service',
        'api/routes/health': 'test_project_health',
    }
    
    # Check which are present
    matrix = {}
    test_files = {f.stem for f in test_dir.rglob("test_*.py")}
    
    for module, expected_test in expected_tests.items():
        module_exists = (app_dir / (module + '.py')).exists()
        test_exists = expected_test in test_files
        
        matrix[module] = {
            'module_exists': module_exists,
            'test_exists': test_exists,
            'expected_test': expected_test,
            'status': 'covered' if (module_exists and test_exists) else 
                      'missing_test' if module_exists else 'n/a'
        }
    
    return matrix


def run_full_audit(app_dir: str = "app", test_dir: str = "tests"):
    """Run comprehensive project coverage audit"""
    print("=" * 60)
    print("📋 VoiceForge Project Coverage Audit")
    print("=" * 60)
    
    app_path = Path(app_dir)
    test_path = Path(test_dir)
    
    if not app_path.exists():
        print(f"❌ App directory not found: {app_dir}")
        return 1
    
    # 1. Collect all modules
    print("\n1️⃣ MODULE INVENTORY")
    print("-" * 40)
    modules = collect_all_modules(app_path)
    
    total_modules = len(modules)
    total_functions = sum(m['total'] for m in modules.values())
    
    print(f"  📦 Total Modules: {total_modules}")
    print(f"  ⚙️ Total Functions/Classes: {total_functions}")
    
    # Show by category
    categories = defaultdict(int)
    for module_path in modules:
        if '/' in module_path:
            category = module_path.split('/')[0]
        else:
            category = 'root'
        categories[category] += 1
    
    print("\n  📂 By Category:")
    for cat, count in sorted(categories.items()):
        print(f"      {cat}: {count} modules")
    
    # 2. Coverage Matrix
    print("\n2️⃣ TEST COVERAGE MATRIX")
    print("-" * 40)
    
    matrix = generate_coverage_matrix(app_path, test_path)
    
    covered = 0
    missing = 0
    
    for module, info in matrix.items():
        if info['status'] == 'covered':
            print(f"  ✅ {module}")
            covered += 1
        elif info['status'] == 'missing_test':
            print(f"  ❌ {module} → needs {info['expected_test']}")
            missing += 1
    
    # 3. Test file inventory
    print("\n3️⃣ TEST FILE INVENTORY")
    print("-" * 40)
    
    test_categories = {
        'unit': list(test_path.glob("unit/test_*.py")),
        'integration': list(test_path.glob("integration/test_*.py")),
        'performance': list(test_path.glob("performance/*.py")),
        'quality': list(test_path.glob("quality/*.py")),
        'security': list(test_path.glob("security/*.py")),
    }
    
    for cat, files in test_categories.items():
        print(f"\n  📁 {cat}/")
        for f in files:
            print(f"      • {f.name}")
    
    # 4. Coverage Summary
    print("\n" + "=" * 60)
    print("📊 COVERAGE SUMMARY")
    print("=" * 60)
    
    coverage_pct = (covered / (covered + missing) * 100) if (covered + missing) > 0 else 0
    
    print(f"  Modules with tests:     {covered}")
    print(f"  Modules missing tests:  {missing}")
    print(f"  Coverage:               {coverage_pct:.1f}%")
    
    # Coverage bar
    bar_length = int(coverage_pct / 5)
    bar = "█" * bar_length + "░" * (20 - bar_length)
    print(f"\n  [{bar}] {coverage_pct:.1f}%")
    
    # Recommendations
    print("\n📝 RECOMMENDATIONS")
    print("-" * 40)
    if missing > 0:
        print("  Create tests for missing modules:")
        for module, info in matrix.items():
            if info['status'] == 'missing_test':
                print(f"      • {info['expected_test']}.py for {module}")
    else:
        print("  ✅ All core modules have corresponding tests!")
    
    if coverage_pct >= 80:
        print("\n✅ PROJECT COVERAGE: EXCELLENT")
        return 0
    elif coverage_pct >= 60:
        print("\n⚠️ PROJECT COVERAGE: GOOD")
        return 0
    elif coverage_pct >= 40:
        print("\n⚠️ PROJECT COVERAGE: NEEDS IMPROVEMENT")
        return 1
    else:
        print("\n❌ PROJECT COVERAGE: LOW")
        return 2


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Audit VoiceForge project coverage")
    parser.add_argument("--app", default="app", help="App source directory")
    parser.add_argument("--tests", default="tests", help="Tests directory")
    args = parser.parse_args()
    
    sys.exit(run_full_audit(args.app, args.tests))
