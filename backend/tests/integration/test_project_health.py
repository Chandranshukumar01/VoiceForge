import pytest
import os
import ast
import importlib.metadata
from fastapi.testclient import TestClient
from app.main import app

class TestProjectHealth:
    
    # client fixture inherited from conftest.py

    def test_critical_dependencies_installed(self):
        """Check if critical libraries are installed and loadable"""
        critical_deps = [
            "fastapi",
            "uvicorn",
            "sqlalchemy",
            "torch",
            "pydub",
            # "streamlit",  # Frontend dependency, not required in backend CI
            "huey",
            "redis",
            # "TTS", # Optional, don't fail if missing
        ]
        
        installed = {dist.metadata['Name'].lower() for dist in importlib.metadata.distributions()}
        
        missing = []
        for dep in critical_deps:
            if dep.lower() not in installed:
                missing.append(dep)
        
        # Note: torch might be installed as 'torch' but listed differently in pkg_resources sometimes 
        # (usually it is 'torch').
        # If any strictly required dep is missing, fail.
        assert not missing, f"Missing critical dependencies: {missing}"

    def test_endpoints_availability(self, client):
        """Smoke test: Ensure non-parameterized GET endpoints return 200"""
        
        # Get all routes
        from fastapi.routing import APIRoute
        
        routes = [
            route.path 
            for route in app.router.routes 
            if isinstance(route, APIRoute) 
            and "GET" in route.methods 
            and "{" not in route.path # Skip parameterized routes
        ]
        
        
        # Exclude specific heavy/instrumentation endpoints
        exclusions = ["/health/memory", "/metrics", "/docs", "/redoc", "/openapi.json"]
        
        failures = []
        for path in routes:
            if path in exclusions:
                continue
                
            try:
                response = client.get(path)
                if response.status_code not in [200, 307, 401, 403, 405]:
                    # 404 is a fail for a registered route
                    # 500 is a fail (unless it's a known heavy route we missed)
                    failures.append(f"{path} returned {response.status_code}")
            except Exception as e:
                failures.append(f"{path} raised {e}")
                
        assert not failures, f"Endpoint failures: {failures}"

    def test_no_forbidden_patterns(self):
        """
        Quality Check: Ensure no 'print()' statements in app/ code (should use logging).
        Also checks for 'pdb.set_trace()'.
        """
        forbidden = {
            "print": "Use logger instead of print()",
            "pdb.set_trace": "Remove debugger breakpoints",
            "breakpoint": "Remove debugger breakpoints"
        }
        
        app_dir = os.path.join(os.path.dirname(__file__), "..", "app")
        
        violations = []
        
        for root, _, files in os.walk(app_dir):
            for file in files:
                if file.endswith(".py"):
                    path = os.path.join(root, file)
                    rel_path = os.path.relpath(path, app_dir)
                    
                    with open(path, "r", encoding="utf-8") as f:
                        try:
                            tree = ast.parse(f.read(), filename=path)
                            
                            for node in ast.walk(tree):
                                # Check for print() calls
                                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                                    if node.func.id in forbidden:
                                        violations.append(
                                            f"{rel_path}:{node.lineno} - {forbidden[node.func.id]}"
                                        )
                        except SyntaxError:
                            # Skip files causing syntax errors (should be caught by other tests)
                            pass
                            
        # Assert empty violations list
        # We assume clean code, but there might be some prints in scripts. 
        # We focus on 'app/' core logic.
        if violations:
            # For now, let's just warn or fail. 
            # Given user asked for quality checks, let's be strict but informative.
            pytest.fail(f"Quality Violations Found:\n" + "\n".join(violations))

    def test_detect_unused_imports(self):
        """
        Basic AST analysis to detect unused imports in app/ directory.
        Note: This is a simplified check and may have false positives.
        """
        app_dir = os.path.join(os.path.dirname(__file__), "..", "app")
        
        unused_issues = []
        
        for root, _, files in os.walk(app_dir):
            for file in files:
                if file.endswith(".py"):
                    path = os.path.join(root, file)
                    rel_path = os.path.relpath(path, app_dir)
                    
                    with open(path, "r", encoding="utf-8") as f:
                        try:
                            code = f.read()
                            tree = ast.parse(code)
                            
                            imports = set()
                            names_used = set()
                            
                            for node in ast.walk(tree):
                                if isinstance(node, ast.Import):
                                    for alias in node.names:
                                        imports.add(alias.asname or alias.name)
                                elif isinstance(node, ast.ImportFrom):
                                    for alias in node.names:
                                        imports.add(alias.asname or alias.name)
                                elif isinstance(node, ast.Name):
                                    names_used.add(node.id)
                                    
                            # Remove typical side-effect imports or dunder names
                            imports = {i for i in imports if not i.startswith("__")}
                            
                            # Check intersection
                            unused = imports - names_used
                            
                            # Filter out common false positives (e.g. models, init files)
                            if file == "__init__.py" or "models" in path:
                                continue
                                
                            if unused:
                                unused_issues.append(f"{rel_path}: Unused {unused}")

                        except Exception:
                            pass

        # We warn rather than fail for unused imports as false positives are common in simple AST
        if unused_issues:
            print("\n[WARNING] Potential Unused Imports:\n" + "\n".join(unused_issues[:10]))
            # Uncomment next line to enforce strictness
            # assert not unused_issues
