"""Documentation integrity checks for the GoldScalper repository.

Checks local Markdown links, duplicate numbered headings, and append-only audit
history. Run from the project root:

    python scripts/lint_docs.py
    python scripts/lint_docs.py --base-ref origin/main
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
ALLOWLIST_PATH = ROOT / "docs" / "audit" / "immutable-history-allowlist.json"
LINK_RE = re.compile(r"!?(?:\[[^\]]*\])\((<[^>]+>|[^\s)]+)(?:\s+[\"'][^)]*[\"'])?\)")
FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
NUMBERED_HEADING_RE = re.compile(
    r"^\s{0,3}#{1,6}\s+(\d+(?:\.\d+)*)(?:[.)-])?(?:\s|$)"
)
PROTECTED_AUDIT_RE = re.compile(
    r"^(?:docs/audit/evidence/.*|"
    r"docs/audit/independent-audit-report-.*\.md|"
    r"docs/audit/remediation-register-.*\.md|"
    r"docs/audit/remediation-addendum-.*\.md|"
    r"docs/audit/wp-[^/]*\.md)$"
)


def remove_fenced_code(markdown: str) -> str:
    """Remove fenced code blocks so examples are not mistaken for links/headings."""
    output: list[str] = []
    fence_char: str | None = None
    fence_length = 0
    for line in markdown.splitlines():
        match = FENCE_RE.match(line)
        if fence_char is None:
            if match:
                token = match.group(1)
                fence_char = token[0]
                fence_length = len(token)
                output.append("")
            else:
                output.append(line)
        else:
            if match:
                token = match.group(1)
                if token[0] == fence_char and len(token) >= fence_length:
                    fence_char = None
                    fence_length = 0
            output.append("")
    return "\n".join(output)


def extract_local_targets(markdown: str) -> list[str]:
    """Return link/image targets that are not external URLs or anchor-only refs."""
    text = remove_fenced_code(markdown)
    targets: list[str] = []
    for match in LINK_RE.finditer(text):
        target = match.group(1)
        if target.startswith("<") and target.endswith(">"):
            target = target[1:-1]
        target = target.replace("\\(", "(").replace("\\)", ")")
        parsed = urlsplit(target)
        if parsed.scheme or parsed.netloc or not parsed.path:
            continue
        targets.append(unquote(parsed.path))
    return targets


def find_broken_links(markdown_path: Path, markdown: str, repo_root: Path = ROOT) -> list[str]:
    """Find local Markdown links/images whose repository target does not exist."""
    errors: list[str] = []
    source = markdown_path if markdown_path.is_absolute() else repo_root / markdown_path
    for target in extract_local_targets(markdown):
        resolved = (source.parent / target).resolve()
        try:
            resolved.relative_to(repo_root.resolve())
        except ValueError:
            errors.append(f"{markdown_path}: link escapes repository root: {target}")
            continue
        if not resolved.exists():
            errors.append(f"{markdown_path}: broken local link: {target}")
    return errors


def find_duplicate_numbered_headings(markdown: str, markdown_path: str = "<memory>") -> list[str]:
    """Reject duplicate numbered section identifiers within one Markdown file."""
    seen: dict[str, int] = {}
    errors: list[str] = []
    for line_number, line in enumerate(remove_fenced_code(markdown).splitlines(), start=1):
        match = NUMBERED_HEADING_RE.match(line)
        if not match:
            continue
        section = match.group(1)
        if section in seen:
            errors.append(
                f"{markdown_path}:{line_number}: duplicate numbered section "
                f"{section}; first declared at line {seen[section]}"
            )
        else:
            seen[section] = line_number
    return errors


def is_protected_audit_path(path: str) -> bool:
    """Return whether a path is an append-only audit/evidence record."""
    normalized = path.replace("\\", "/").removeprefix("goldscalper-ea/")
    return bool(PROTECTED_AUDIT_RE.match(normalized))


def parse_name_status(output: str) -> list[tuple[str, str]]:
    changes: list[tuple[str, str]] = []
    for line in output.splitlines():
        if not line.strip():
            continue
        fields = line.split("\t", 1)
        if len(fields) != 2:
            raise ValueError(f"unexpected git diff --name-status line: {line!r}")
        changes.append((fields[0], fields[1]))
    return changes


def check_protected_history_changes(
    changes: list[tuple[str, str]],
    allowlist: dict[str, str],
    blob_sha_by_path: dict[str, str],
) -> list[str]:
    """Block edits/deletions of audit snapshots; permit only pinned exact restorations."""
    errors: list[str] = []
    for status, path in changes:
        normalized = path.replace("\\", "/").removeprefix("goldscalper-ea/")
        is_allowlist_file = normalized == "docs/audit/immutable-history-allowlist.json"
        if status.startswith("A"):
            continue
        if is_allowlist_file:
            errors.append(f"{path}: immutable-history allowlist cannot be modified or deleted")
            continue
        if not is_protected_audit_path(normalized):
            continue
        expected = allowlist.get(normalized)
        actual = blob_sha_by_path.get(normalized)
        if status.startswith("M") and expected and actual == expected:
            continue
        errors.append(
            f"{path}: audit/evidence history is append-only; add a new dated file. "
            "A modification is permitted only when its blob matches the exact restoration allowlist."
        )
    return errors


def load_allowlist(path: Path = ALLOWLIST_PATH) -> dict[str, str]:
    if not path.exists():
        return {}
    payload = json.loads(path.read_text(encoding="utf-8"))
    restorations = payload.get("restorations", [])
    return {
        str(item["path"]): str(item["blob_sha"])
        for item in restorations
    }


def git_output(*args: str) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return result.stdout


def changed_paths(base_ref: str) -> list[tuple[str, str]]:
    output = git_output("diff", "--name-status", "--no-renames", f"{base_ref}...HEAD")
    return parse_name_status(output)


def blob_sha(path: str) -> str | None:
    normalized = path.removeprefix("goldscalper-ea/")
    candidate = ROOT / normalized
    if not candidate.is_file():
        return None
    result = subprocess.run(
        ["git", "hash-object", str(candidate)],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return result.stdout.strip()


def lint_repository(base_ref: str | None = None) -> list[str]:
    errors: list[str] = []
    markdown_files = sorted(
        path for path in ROOT.rglob("*.md")
        if ".git" not in path.parts and ".venv" not in path.parts
    )
    for path in markdown_files:
        relative = path.relative_to(ROOT).as_posix()
        # Dated audit snapshots may reference historical branch paths by design.
        if not relative.startswith("docs/audit/"):
            content = path.read_text(encoding="utf-8")
            errors.extend(find_broken_links(Path(relative), content))
            errors.extend(find_duplicate_numbered_headings(content, relative))

    if base_ref:
        try:
            changes = changed_paths(base_ref)
            allowlist = load_allowlist()
            hashes = {
                path.removeprefix("goldscalper-ea/"): value
                for _status, path in changes
                if is_protected_audit_path(path)
                if (value := blob_sha(path)) is not None
            }
            errors.extend(check_protected_history_changes(changes, allowlist, hashes))
        except (subprocess.CalledProcessError, ValueError, json.JSONDecodeError) as exc:
            errors.append(f"history diff check failed: {exc}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--base-ref",
        help="compare audit/evidence history with this Git ref (for pull requests)",
    )
    args = parser.parse_args()
    errors = lint_repository(args.base_ref)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        print(f"documentation lint failed: {len(errors)} finding(s)", file=sys.stderr)
        return 1
    print("documentation lint passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
