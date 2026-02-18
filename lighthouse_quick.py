#!/usr/bin/env python3
"""
Quick VoiceForge Lighthouse Benchmark Analysis
"""

import os
import re
from pathlib import Path
from collections import defaultdict

BACKEND_DIR = Path("backend/app")
OUTPUT_FILE = Path("docs/LIGHTHOUSE_BENCHMARK_REPORT.md")

# Get all Python files
py_files = list(BACKEND_DIR.rglob('*.py'))
print(f"Found {len(py_files)} Python files")

# Analysis results
results = []
grade_counts = defaultdict(int)

for filepath in py_files:
    try:
        content = filepath.read_text(encoding='utf-8', errors='ignore')
        lines = content.split('\n')
        total_lines = len(lines)
        code_lines = len([l for l in lines if l.strip() and not l.strip().startswith('#')])
        size_bytes = len(content.encode('utf-8'))
        size_kb = size_bytes / 1024
        
        # Calculate grade
        if size_bytes < 5120 and total_lines < 200:
            grade = 'A'
        elif size_bytes < 10240 and total_lines < 500:
            grade = 'B'
        elif size_bytes < 15360 and total_lines < 800:
            grade = 'C'
        elif size_bytes < 20480 and total_lines < 1000:
            grade = 'D'
        else:
            grade = 'F'
        
        # Security check
        security_issues = []
        if re.search(r'eval\s*\(|exec\s*\(|pickle\.loads', content):
            security_issues.append('unsafe_eval')
        if re.search(r'(API_KEY|SECRET_KEY|PASSWORD)\s*=\s*["\'][^"\']+["\']', content):
            security_issues.append('hardcoded_secret')
        
        # Heavy imports
        heavy_imports = []
        for imp in ['torch', 'transformers', 'whisper', 'kokoro', 'numpy']:
            if re.search(rf'import\s+{imp}|from\s+{imp}', content):
                heavy_imports.append(imp)
        
        # Complexity
        complexity = len(re.findall(r'\bif\b|\belif\b|\bwhile\b|\bfor\b', content))
        
        results.append({
            'name': filepath.name,
            'size_kb': round(size_kb, 2),
            'lines': total_lines,
            'code_lines': code_lines,
            'grade': grade,
            'complexity': complexity,
            'security': len(security_issues),
            'heavy': len(heavy_imports)
        })
        grade_counts[grade] += 1
        
    except Exception as e:
        print(f"Error reading {filepath}: {e}")

# Calculate scores
total = len(results)
performance = min(100, 100 - (grade_counts.get('F', 0) / max(total, 1) * 40) - (grade_counts.get('D', 0) / max(total, 1) * 20))
security_score = min(100, 100 - sum(r['security'] for r in results) / max(total, 1) * 100)
code_quality = min(100, 100 - (grade_counts.get('F', 0) / max(total, 1) * 30))
overall = (performance + security_score + code_quality) / 3

# Generate report
report = f"""# VoiceForge Lighthouse Benchmark Report

**Generated**: 2026-02-17  
**Scope**: backend/app (Python files only)

---

## Executive Summary

```
VOICEFORGE LIGHTHOUSE SCORE: {overall:.0f}/100

Performance     {'█' * int(performance/10) + '░' * (10-int(performance/10))}  {performance:.0f}/100
Security        {'█' * int(security_score/10) + '░' * (10-int(security_score/10))}  {security_score:.0f}/100  
Code Quality    {'█' * int(code_quality/10) + '░' * (10-int(code_quality/10))}  {code_quality:.0f}/100

OVERALL: {overall:.0f}/100
```

| Metric | Value |
|--------|-------|
| Total Python Files | {total} |
| Average Grade | {max(set([r['grade'] for r in results]), key=lambda x: sum(1 for r in results if r['grade']==x))} |
| Files Needing Split | {grade_counts.get('F', 0) + grade_counts.get('D', 0)} |
| Security Issues | {sum(r['security'] for r in results)} |
| Heavy Import Files | {sum(1 for r in results if r['heavy'] > 0)} |

## Grade Distribution

| Grade | Count | Status |
|-------|-------|--------|
| A | {grade_counts.get('A', 0)} | ✅ |
| B | {grade_counts.get('B', 0)} | ✅ |
| C | {grade_counts.get('C', 0)} | ⚠️ |
| D | {grade_counts.get('D', 0)} | ❌ |
| F | {grade_counts.get('F', 0)} | ❌ |

## Top 20 Files by Size

| File | Size (KB) | Lines | Grade | Complexity |
|------|-----------|-------|-------|------------|
"""

# Add top 20 files
sorted_results = sorted(results, key=lambda x: x['size_kb'], reverse=True)[:20]
for r in sorted_results:
    report += f"| {r['name']} | {r['size_kb']} | {r['lines']} | {r['grade']} | {r['complexity']} |\n"

report += """
## Recommendations

"""

f_files = [r for r in results if r['grade'] == 'F']
if f_files:
    report += f"### Critical (Grade F) - {len(f_files)} files\n"
    for r in f_files[:5]:
        report += f"- {r['name']} ({r['size_kb']} KB, {r['lines']} lines)\n"
    report += "\n"

d_files = [r for r in results if r['grade'] == 'D']
if d_files:
    report += f"### Needs Attention (Grade D) - {len(d_files)} files\n"
    for r in d_files[:5]:
        report += f"- {r['name']} ({r['size_kb']} KB)\n"
    report += "\n"

report += """### Action Items
1. Split Grade F files into smaller modules
2. Refactor Grade D files to reduce complexity
3. Address security issues (eval/exec usage)
4. Implement lazy loading for heavy imports
5. Add docstrings to undocumented functions

---

*Generated by VoiceForge Lighthouse Benchmark*
"""

OUTPUT_FILE.write_text(report, encoding='utf-8')
print(f"✅ Report saved to {OUTPUT_FILE}")
print(f"Overall Score: {overall:.0f}/100")
