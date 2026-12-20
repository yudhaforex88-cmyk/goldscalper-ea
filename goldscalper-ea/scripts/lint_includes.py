"""Fail when a project MQL5 include cannot be resolved."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MQL5_ROOT = ROOT / "src" / "MQL5"
INCLUDE_ROOT = MQL5_ROOT / "Include"
PATTERN = re.compile(r'^\s*#include\s*([<"])([^>"]+)[>"]', re.MULTILINE)


def main() -> int:
    errors: list[str] = []
    files = sorted(
        path for path in MQL5_ROOT.rglob("*")
        if path.is_file() and path.suffix.lower() in {".mq5", ".mqh"}
    )
    for source in files:
        source_text = source.read_text(encoding="utf-8", errors="replace")
        for delimiter, include in PATTERN.findall(source_text):
            # Angle-bracket includes outside the project namespace are MQL5
            # standard-library dependencies (for example <Trade/Trade.mqh>).
            if delimiter == "<" and not include.startswith("GoldScalper/"):
                continue
            candidate = (
                INCLUDE_ROOT / include
                if include.startswith("GoldScalper/")
                else source.parent / include
            )
            if not candidate.resolve().is_file():
                errors.append(
                    f"{source.relative_to(ROOT)}: unresolved project include {include}"
                )
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"include lint passed: {len(files)} MQL5 source files scanned")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
