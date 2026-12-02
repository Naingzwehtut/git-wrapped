#!/usr/bin/env python3
"""Check that every place that states the version agrees. Usage: python3 tests/check_versions.py"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def grab(path, pattern):
    m = re.search(pattern, (ROOT / path).read_text(encoding="utf-8"), re.M)
    return m.group(1) if m else None


found = {
    "python/pyproject.toml": grab("python/pyproject.toml", r'^version\s*=\s*"([^"]+)"'),
    "python/src/git_wrapped/__init__.py": grab("python/src/git_wrapped/__init__.py", r'__version__\s*=\s*"([^"]+)"'),
    "js/package.json": json.loads((ROOT / "js/package.json").read_text(encoding="utf-8")).get("version"),
    "js/src/cli.js": grab("js/src/cli.js", r'VERSION\s*=\s*"([^"]+)"'),
    "go/cmd/git-wrapped/main.go": grab("go/cmd/git-wrapped/main.go", r'version\s*=\s*"([^"]+)"'),
}
for path, version in found.items():
    print(f"  {version or 'MISSING':10} {path}")
if None in found.values() or len(set(found.values())) != 1:
    print("Versions do not match.")
    sys.exit(1)
print("All versions match.")
