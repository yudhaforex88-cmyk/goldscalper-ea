"""Fail when an MQL5 include cannot be resolved inside the project."""
from __future__ import annotations
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INCLUDE_ROOT = ROOT / "src" / "MQL5" / "Include"
SOURCE_ROOTS = (ROOT / "src" / "MQL5" / "Experts", INCLUDE_ROOT,
                ROOT / "src" / "MQL5" / "Indicators")
PATTERN = re.compile(r'^\s*#include\s*[<"]([^>"]+)[>"]', re.MULTILINE)

def main() -> int:
    errors: list[str] = []
    files = [p for root in SOURCE_ROOTS for p in root.rglob("*")
             if p.suffix.lower() in {".mq5", ".mqh"}]
    for source in files:
        text = source.read_text(encoding="utf-8", errors="replace")
        for include in PATTERN.findall(text):
            candidate = (INCLUDE_ROOT / include if include.startswith("GoldScalper/")
                         else source.parent / include)
            if not candidate.resolve().is_file():
                errors.append(f"{source.relative_to(ROOT)}: unresolved include {include}")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"include lint passed: {len(files)} MQL5 source files scanned")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
