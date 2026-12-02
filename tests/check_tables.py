#!/usr/bin/env python3
"""Check that the lookup tables are identical in the Go, Python and JS versions.

The golden tests only cover extensions that appear in the fixture repos, so a
mapping added to one version but not the others would slip through. Usage:

    python3 tests/check_tables.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = {
    "python": ROOT / "python/src/git_wrapped/stats.py",
    "js": ROOT / "js/src/stats.js",
    "go": ROOT / "go/cmd/git-wrapped/stats.go",
}
# (table name per language, whether entries are key: value pairs)
TABLES = {
    "extensions": ({"python": "EXTENSIONS", "js": "EXTENSIONS", "go": "extensions"}, True),
    "filenames": ({"python": "FILENAMES", "js": "FILENAMES", "go": "filenames"}, True),
    "lockfiles": ({"python": "LOCKFILES", "js": "LOCKFILES", "go": "lockfiles"}, False),
}
PAIR = re.compile(r'"?([\w.+#-]+)"?\s*:\s*"([^"]*)"')
STRING = re.compile(r'"([^"]+)"')


def table_body(src, name):
    # Python `NAME = {`, JS `NAME = {` / `NAME = new Set([`, Go `name = map[string]T{`
    m = re.search(rf"\b{name}\s*=[^{{\n]*?(\{{|\(\[)", src)
    if not m:
        raise SystemExit(f"table {name} not found")
    end = src.index("}" if m.group(1) == "{" else "])", m.end())
    return src[m.end():end]


def main():
    sources = {lang: path.read_text(encoding="utf-8") for lang, path in FILES.items()}
    ok = True
    for table, (names, pairs) in TABLES.items():
        found = {}
        for lang, src in sources.items():
            body = table_body(src, names[lang])
            if pairs:
                found[lang] = dict(PAIR.findall(body))
            else:
                # Go writes sets as "x": true
                found[lang] = set(STRING.findall(body))
        ref = found["python"]
        for lang, value in found.items():
            if value != ref:
                ok = False
                extra = set(value) - set(ref)
                missing = set(ref) - set(value)
                print(f"FAIL  {table}: {lang} differs from python"
                      f" (missing {sorted(missing)}, extra {sorted(extra)})")
        if all(v == ref for v in found.values()):
            print(f"  ok    {table} ({len(ref)} entries)")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
