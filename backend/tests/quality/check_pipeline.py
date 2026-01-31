"""
VoiceForge - CI/CD Pipeline Health Checker
--------------------------------------------
Validates the project's CI/CD pipeline:
- GitHub Actions workflow syntax
- Required secrets checklist
- Pipeline stage validation
- Docker build compatibility
- Environment configuration
"""

import os
import sys
import yaml
import subprocess
from pathlib import Path


def check_workflow_files(workflows_dir: Path) -> tuple[bool, list]:
    """Check GitHub Actions workflow files for syntax errors"""
    print("\n1️⃣ WORKFLOW FILE VALIDATION")
    print("-" * 40)
    
    issues = []
    
    if not workflows_dir.exists():
        print(f"  ⚠️ Workflows directory not found: {workflows_dir}")
        return False, ["Workflows directory missing"]
    
    workflow_files = list(workflows_dir.glob("*.yml")) + list(workflows_dir.glob("*.yaml"))
    
    if not workflow_files:
        print("  ⚠️ No workflow files found")
        return False, ["No workflow files"]
    
    for wf_file in workflow_files:
        try:
            with open(wf_file, 'r') as f:
                workflow = yaml.safe_load(f)
            
            # Validate required fields
            if 'name' not in workflow:
                issues.append(f"{wf_file.name}: Missing 'name' field")
            if 'on' not in workflow:
                issues.append(f"{wf_file.name}: Missing 'on' trigger")
            if 'jobs' not in workflow:
                issues.append(f"{wf_file.name}: Missing 'jobs' section")
            else:
                # Validate each job
                for job_name, job_config in workflow.get('jobs', {}).items():
                    if 'runs-on' not in job_config:
                        issues.append(f"{wf_file.name}: Job '{job_name}' missing 'runs-on'")
                    if 'steps' not in job_config:
                        issues.append(f"{wf_file.name}: Job '{job_name}' missing 'steps'")
            
            print(f"  ✅ {wf_file.name}: Valid YAML syntax")
            
        except yaml.YAMLError as e:
            issues.append(f"{wf_file.name}: YAML Error - {e}")
            print(f"  ❌ {wf_file.name}: YAML syntax error")
        except Exception as e:
            issues.append(f"{wf_file.name}: {e}")
            print(f"  ⚠️ {wf_file.name}: Error reading file")
    
    return len(issues) == 0, issues


def check_required_secrets() -> list[str]:
    """List secrets required by workflows"""
    print("\n2️⃣ REQUIRED SECRETS CHECKLIST")
    print("-" * 40)
    
    required_secrets = [
        ("DOCKER_USERNAME", "Docker Hub authentication"),
        ("DOCKER_PASSWORD", "Docker Hub password/token"),
        ("SSH_KEY", "Deployment server SSH key (optional)"),
        ("PYPI_TOKEN", "PyPI publishing token (optional)"),
    ]
    
    print("  📋 Required GitHub Secrets:")
    for secret_name, description in required_secrets:
        print(f"      • {secret_name}: {description}")
    
    return [s[0] for s in required_secrets]


def check_dockerfile_syntax(dockerfile_path: Path) -> tuple[bool, list]:
    """Validate Dockerfile syntax"""
    print("\n3️⃣ DOCKERFILE VALIDATION")
    print("-" * 40)
    
    issues = []
    
    if not dockerfile_path.exists():
        print(f"  ❌ Dockerfile not found: {dockerfile_path}")
        return False, ["Dockerfile missing"]
    
    with open(dockerfile_path, 'r') as f:
        lines = f.readlines()
    
    has_from = False
    has_cmd_or_entrypoint = False
    
    for i, line in enumerate(lines, 1):
        line = line.strip()
        if line.startswith('FROM '):
            has_from = True
        if line.startswith('CMD ') or line.startswith('ENTRYPOINT '):
            has_cmd_or_entrypoint = True
    
    if not has_from:
        issues.append("Missing FROM instruction")
        print("  ❌ Missing FROM instruction")
    else:
        print("  ✅ FROM instruction present")
    
    if not has_cmd_or_entrypoint:
        issues.append("Missing CMD or ENTRYPOINT")
        print("  ⚠️ Missing CMD or ENTRYPOINT (may be intentional)")
    else:
        print("  ✅ CMD/ENTRYPOINT present")
    
    return len(issues) == 0, issues


def check_docker_compose(compose_path: Path) -> tuple[bool, list]:
    """Validate docker-compose.yml"""
    print("\n4️⃣ DOCKER COMPOSE VALIDATION")
    print("-" * 40)
    
    issues = []
    
    if not compose_path.exists():
        print(f"  ❌ docker-compose.yml not found")
        return False, ["docker-compose.yml missing"]
    
    try:
        with open(compose_path, 'r') as f:
            compose = yaml.safe_load(f)
        
        # Validate structure
        if 'services' not in compose:
            issues.append("Missing 'services' section")
            print("  ❌ Missing 'services' section")
        else:
            services = compose['services']
            print(f"  ✅ Found {len(services)} service(s):")
            for svc_name, svc_config in services.items():
                has_build = 'build' in svc_config
                has_image = 'image' in svc_config
                if not has_build and not has_image:
                    issues.append(f"Service '{svc_name}' missing build or image")
                print(f"      • {svc_name}: {'build' if has_build else 'image'}")
        
        # Check for volumes
        if 'volumes' in compose:
            print(f"  ✅ Volumes defined: {list(compose['volumes'].keys())}")
        
        # Check for networks
        if 'networks' in compose:
            print(f"  ✅ Networks defined: {list(compose['networks'].keys())}")
            
    except yaml.YAMLError as e:
        issues.append(f"YAML Error: {e}")
        print(f"  ❌ YAML syntax error")
    
    return len(issues) == 0, issues


def check_env_files(root_dir: Path) -> dict:
    """Check for environment configuration files"""
    print("\n5️⃣ ENVIRONMENT CONFIGURATION")
    print("-" * 40)
    
    env_files = {
        ".env": root_dir / ".env",
        ".env.example": root_dir / ".env.example",
        "backend/.env": root_dir / "backend" / ".env",
    }
    
    results = {}
    for name, path in env_files.items():
        exists = path.exists()
        results[name] = exists
        status = "✅ Found" if exists else "❌ Missing"
        print(f"  {status}: {name}")
    
    return results


def run_pipeline_check(project_root: str = "."):
    """Run complete pipeline health check"""
    print("=" * 60)
    print("🔧 VoiceForge Pipeline Health Checker")
    print("=" * 60)
    
    root = Path(project_root).resolve()
    
    results = {
        "workflows_valid": False,
        "dockerfile_valid": False,
        "compose_valid": False,
        "env_configured": False
    }
    
    # 1. Check workflow files
    workflows_dir = root / ".github" / "workflows"
    results["workflows_valid"], workflow_issues = check_workflow_files(workflows_dir)
    
    # 2. Required secrets (informational)
    check_required_secrets()
    
    # 3. Dockerfile validation
    backend_dockerfile = root / "backend" / "Dockerfile"
    results["dockerfile_valid"], _ = check_dockerfile_syntax(backend_dockerfile)
    
    # 4. Docker Compose validation
    compose_file = root / "docker-compose.yml"
    results["compose_valid"], _ = check_docker_compose(compose_file)
    
    # 5. Environment files
    env_results = check_env_files(root)
    results["env_configured"] = env_results.get(".env.example", False)
    
    # --- Summary ---
    print("\n" + "=" * 60)
    print("📊 PIPELINE HEALTH SUMMARY")
    print("=" * 60)
    print(f"  Workflows:        {'✅ VALID' if results['workflows_valid'] else '⚠️ ISSUES'}")
    print(f"  Dockerfile:       {'✅ VALID' if results['dockerfile_valid'] else '❌ INVALID'}")
    print(f"  Docker Compose:   {'✅ VALID' if results['compose_valid'] else '❌ INVALID'}")
    print(f"  Environment:      {'✅ CONFIGURED' if results['env_configured'] else '⚠️ CHECK'}")
    
    # Overall status
    passed = sum(results.values())
    total = len(results)
    
    if passed == total:
        print("\n✅ PIPELINE HEALTH: GOOD")
        return 0
    elif passed >= total // 2:
        print("\n⚠️ PIPELINE HEALTH: NEEDS ATTENTION")
        return 1
    else:
        print("\n❌ PIPELINE HEALTH: CRITICAL ISSUES")
        return 2


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Check VoiceForge pipeline health")
    parser.add_argument("--root", default="..", help="Project root directory")
    args = parser.parse_args()
    
    sys.exit(run_pipeline_check(args.root))
