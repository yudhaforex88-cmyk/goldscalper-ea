"""Documentation integrity checks for the GoldScalper repository."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
ALLOWLIST_RELATIVE_PATH = "docs/audit/immutable-history-allowlist.json"
LEGACY_HISTORY_EXCEPTIONS_RELATIVE_PATH = "docs/audit/legacy-history-exceptions-2026-12-25.json"
ALLOWLIST_PATH = ROOT / ALLOWLIST_RELATIVE_PATH
LINK_RE = re.compile(r"!?(?:\[[^\]]*\])\((<[^>]+>|[^\s)]+)(?:\s+[\"'][^)]*[\"'])?\)")
REFERENCE_DEF_RE = re.compile(r"^\s{0,3}\[([^\]]+)\]:\s*(\S+)", re.MULTILINE)
REFERENCE_USE_RE = re.compile(r"(?<!!)\[([^\]]+)\](?:\[([^\]]*)\])?")
FENCE_RE = re.compile(r"^\s{0,3}(\x60{3,}|~{3,})")
NUMBERED_HEADING_RE = re.compile(r"^\s{0,3}#{1,6}\s+(\d+(?:\.\d+)*)(?:[.)-])?(?:\s|$)")
PROTECTED_AUDIT_RE = re.compile(r"^docs/audit/.+")

# Bootstrap trust is compiled in so a PR cannot authorize its own history rewrite.
BOOTSTRAP_ALLOWLIST = {
    "docs/audit/independent-audit-report-2026-12-22-g22.md":
        "ac98d417ae9a9d18034bed5eef29b3bc65c9191bcda2ad06327ba6fc1e3df178",
    "docs/audit/evidence/MT5-G22-COMPILE-PARITY-2026-12-22.md":
        "1e2991fc1d0ed090150c1b687537ace8315deed964406e902e1803aa65dfba73",
}

# The history policy takes effect from this synchronized PR #7 HEAD. This
# intentionally excludes pre-policy development commits while keeping every
# subsequent commit in the PR/push range subject to commit-by-commit checks.
AUDIT_HISTORY_POLICY_BASELINE_SHA = "fefcd7b0f18208f6efddc48be70dfdce80ee023bef4e38594a8cc5db770d7c7b"

CHANGE_IMPACT_RULES = {
    "src/MQL5/Include/GoldScalper/Logging/CsvWriter.mqh": ("docs/csv-schema.md",),
    "src/MQL5/Include/GoldScalper/Config/ParamHashContract.mqh": (
        "docs/param-hash.md", "docs/adr-002-alur-logika.md",
    ),
    "src/MQL5/Include/GoldScalper/Config/Inputs.mqh": (
        "docs/parameter-inventory.md", "docs/parameters.md",
    ),
}


def normalize_repo_path(path: str) -> str:
    return path.replace("\\", "/").removeprefix("goldscalper-ea/")


def remove_fenced_code(markdown: str) -> str:
    output: list[str] = []
    fence_char: str | None = None
    fence_length = 0
    for line in markdown.splitlines():
        match = FENCE_RE.match(line)
        if fence_char is None:
            if match:
                token = match.group(1)
                fence_char, fence_length = token[0], len(token)
                output.append("")
            else:
                output.append(line)
        else:
            if match:
                token = match.group(1)
                if token[0] == fence_char and len(token) >= fence_length:
                    fence_char, fence_length = None, 0
            output.append("")
    return "\n".join(output)


def extract_local_targets(markdown: str) -> list[str]:
    text = remove_fenced_code(markdown)
    targets: list[str] = []
    definitions = {key.strip().lower(): value for key, value in REFERENCE_DEF_RE.findall(text)}
    for match in LINK_RE.finditer(text):
        target = match.group(1).strip("<>")
        parsed = urlsplit(target)
        if not parsed.scheme and not parsed.netloc and parsed.path:
            targets.append(unquote(parsed.path))
    without_inline = LINK_RE.sub("", text)
    without_definitions = REFERENCE_DEF_RE.sub("", without_inline)
    for match in REFERENCE_USE_RE.finditer(without_definitions):
        label = (match.group(2) or match.group(1)).strip().lower()
        target = definitions.get(label)
        if target:
            parsed = urlsplit(target.strip("<>"))
            if not parsed.scheme and not parsed.netloc and parsed.path:
                targets.append(unquote(parsed.path))
    return targets


def find_broken_links(markdown_path: Path, markdown: str, repo_root: Path = ROOT) -> list[str]:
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


def find_broken_anchors(markdown_path: Path, markdown: str, repo_root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    source = markdown_path if markdown_path.is_absolute() else repo_root / markdown_path
    text = remove_fenced_code(markdown)
    for match in LINK_RE.finditer(text):
        target = match.group(1).strip("<>")
        parsed = urlsplit(target)
        if parsed.scheme or parsed.netloc or not parsed.fragment:
            continue
        resolved = (source.parent / unquote(parsed.path)).resolve() if parsed.path else source
        if not resolved.is_file():
            continue
        content = remove_fenced_code(resolved.read_text(encoding="utf-8"))
        headings = re.findall(r"^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$", content, re.MULTILINE)
        def slug(value: str) -> str:
            value = re.sub(r"[\x60*_~]", "", value).strip().lower()
            value = re.sub(r"[^\w\- ]", "", value)
            return re.sub(r"\s+", "-", value)
        if unquote(parsed.fragment).lower() not in {slug(item) for item in headings}:
            errors.append(f"{markdown_path}: broken local anchor: {target}")
    return errors


def find_duplicate_numbered_headings(markdown: str, markdown_path: str = "<memory>") -> list[str]:
    seen: dict[str, int] = {}
    errors: list[str] = []
    for line_number, line in enumerate(remove_fenced_code(markdown).splitlines(), start=1):
        match = NUMBERED_HEADING_RE.match(line)
        if not match:
            continue
        section = match.group(1)
        if section in seen:
            errors.append(
                f"{markdown_path}:{line_number}: duplicate numbered section {section}; "
                f"first declared at line {seen[section]}"
            )
        else:
            seen[section] = line_number
    return errors


def is_protected_audit_path(path: str) -> bool:
    return bool(PROTECTED_AUDIT_RE.match(normalize_repo_path(path)))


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
    changes: list[tuple[str, str]], allowlist: dict[str, str],
    blob_sha_by_path: dict[str, str],
) -> list[str]:
    errors: list[str] = []
    for status, path in changes:
        normalized = normalize_repo_path(path)
        if status.startswith("A"):
            continue
        if normalized == ALLOWLIST_RELATIVE_PATH:
            errors.append(f"{path}: immutable-history allowlist cannot be modified or deleted")
            continue
        if not is_protected_audit_path(normalized):
            continue
        expected, actual = allowlist.get(normalized), blob_sha_by_path.get(normalized)
        if status.startswith("M") and expected and actual == expected:
            continue
        errors.append(
            f"{path}: audit/evidence history is append-only; add a new dated file. "
            "Only exact-byte restorations pinned in the trusted base allowlist are permitted."
        )
    return errors


def git_output(*args: str, check: bool = True) -> str:
    result = subprocess.run(
        ["git", *args], cwd=ROOT, check=check, capture_output=True,
        text=True, encoding="utf-8",
    )
    return result.stdout


def git_path_from_repository_root(path: str) -> str:
    prefix = git_output("rev-parse", "--show-prefix").strip()
    return f"{prefix}{path}"


def allowlist_exists_in_ref(base_ref: str) -> bool:
    trusted_path = git_path_from_repository_root(ALLOWLIST_RELATIVE_PATH)
    result = subprocess.run(
        ["git", "cat-file", "-e", f"{base_ref}:{trusted_path}"],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
    )
    if result.returncode == 0:
        return True
    if "does not exist in" in result.stderr or "exists on disk, but not in" in result.stderr:
        return False
    raise RuntimeError(f"cannot inspect allowlist in base ref {base_ref}: {result.stderr.strip()}")


def parse_allowlist(payload: dict) -> dict[str, str]:
    result: dict[str, str] = {}
    for item in payload.get("restorations", []):
        path, digest = normalize_repo_path(str(item["path"])), str(item["blob_sha"])
        if not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError(f"invalid SHA-256 for allowlist entry {path}")
        result[path] = digest
    return result


def load_allowlist(base_ref: str | None = None) -> dict[str, str]:
    """Read allowlist only from trusted base history; never from candidate working tree."""
    if base_ref and allowlist_exists_in_ref(base_ref):
        raw = git_output("show", f"{base_ref}:{git_path_from_repository_root(ALLOWLIST_RELATIVE_PATH)}")
        return parse_allowlist(json.loads(raw))
    return dict(BOOTSTRAP_ALLOWLIST)


def parse_legacy_history_exceptions(payload: dict) -> dict[str, dict]:
    """Validate narrowly scoped legacy exceptions stored in trusted Base history."""
    if not isinstance(payload, dict):
        raise ValueError("legacy history exception manifest must be an object")

    version = payload.get("version")
    if isinstance(version, bool) or not isinstance(version, int) or version != 1:
        raise ValueError("unsupported legacy history exception manifest version")

    if "exceptions" not in payload:
        raise ValueError("legacy history exception manifest is missing required field: exceptions")
    entries = payload["exceptions"]
    if not isinstance(entries, list):
        raise ValueError("legacy history exception manifest field 'exceptions' must be an array")

    result: dict[str, dict] = {}
    required_fields = {
        "path",
        "initial_addition_commit",
        "permitted_modification_commits",
        "final_content_sha256",
    }
    for index, item in enumerate(entries):
        if not isinstance(item, dict):
            raise ValueError(f"legacy exception entry {index} must be an object")
        missing = required_fields - item.keys()
        if missing:
            raise ValueError(
                f"legacy exception entry {index} is missing required fields: "
                + ", ".join(sorted(missing))
            )

        raw_path = item["path"]
        initial = item["initial_addition_commit"]
        commits = item["permitted_modification_commits"]
        digest = item["final_content_sha256"]
        if not isinstance(raw_path, str):
            raise ValueError(f"legacy exception entry {index} field 'path' must be a string")
        if not isinstance(initial, str):
            raise ValueError(
                f"legacy exception entry {index} field 'initial_addition_commit' must be a string"
            )
        if not isinstance(commits, list) or any(not isinstance(value, str) for value in commits):
            raise ValueError(
                f"legacy exception entry {index} field "
                "'permitted_modification_commits' must be an array of strings"
            )
        if not isinstance(digest, str):
            raise ValueError(
                f"legacy exception entry {index} field 'final_content_sha256' must be a string"
            )

        path = normalize_repo_path(raw_path)
        if not is_protected_audit_path(path):
            raise ValueError(f"legacy exception path is not protected audit evidence: {path}")
        if not re.fullmatch(r"[0-9a-f]{64}", initial):
            raise ValueError(f"invalid initial-addition commit for {path}")
        if not commits or any(not re.fullmatch(r"[0-9a-f]{64}", value) for value in commits):
            raise ValueError(f"invalid permitted modification commits for {path}")
        if len(set(commits)) != len(commits) or initial in commits:
            raise ValueError(f"duplicate or conflicting commits in legacy exception for {path}")
        if not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError(f"invalid final SHA-256 for {path}")
        if path in result:
            raise ValueError(f"duplicate legacy exception path: {path}")
        result[path] = {
            "initial_addition_commit": initial,
            "permitted_modification_commits": set(commits),
            "final_content_sha256": digest,
        }
    return result


def load_legacy_history_exceptions(base_ref: str) -> dict[str, dict]:
    """Load exception policy only from the trusted PR Base, never candidate files."""
    if not ref_contains_path(base_ref, LEGACY_HISTORY_EXCEPTIONS_RELATIVE_PATH):
        return {}
    trusted_path = git_path_from_repository_root(LEGACY_HISTORY_EXCEPTIONS_RELATIVE_PATH)
    raw = git_output("show", f"{base_ref}:{trusted_path}")
    return parse_legacy_history_exceptions(json.loads(raw))


def check_bootstrap_allowlist(base_ref: str) -> list[str]:
    if allowlist_exists_in_ref(base_ref) or not ALLOWLIST_PATH.is_file():
        return []
    try:
        candidate = parse_allowlist(json.loads(ALLOWLIST_PATH.read_text(encoding="utf-8")))
    except (OSError, KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        return [f"{ALLOWLIST_RELATIVE_PATH}: invalid bootstrap allowlist: {exc}"]
    if candidate != BOOTSTRAP_ALLOWLIST:
        return [
            f"{ALLOWLIST_RELATIVE_PATH}: initial allowlist must exactly match "
            "the restoration hashes pinned in lint_docs.py"
        ]
    return []


def changed_paths(base_ref: str) -> list[tuple[str, str]]:
    return parse_name_status(git_output(
        "diff", "--name-status", "--no-renames", f"{base_ref}...HEAD"
    ))


def ref_contains_path(ref: str, path: str) -> bool:
    repo_path = git_path_from_repository_root(path)
    result = subprocess.run(
        ["git", "cat-file", "-e", f"{ref}:{repo_path}"],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
    )
    if result.returncode == 0:
        return True
    if "does not exist in" in result.stderr or "exists on disk, but not in" in result.stderr:
        return False
    raise RuntimeError(f"cannot inspect {path} in ref {ref}: {result.stderr.strip()}")


def audit_history_base_ref(base_ref: str) -> str:
    """Use the trusted PR base when it has the policy; otherwise use its pinned rollout baseline."""
    if ref_contains_path(base_ref, "scripts/lint_docs.py"):
        return base_ref
    result = subprocess.run(
        ["git", "merge-base", "--is-ancestor", AUDIT_HISTORY_POLICY_BASELINE_SHA, "HEAD"],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
    )
    if result.returncode == 0:
        return AUDIT_HISTORY_POLICY_BASELINE_SHA
    if result.returncode == 1:
        return base_ref
    raise RuntimeError(
        "cannot determine audit-history policy baseline ancestry: "
        + result.stderr.strip()
    )


def check_new_audit_file_history(
    base_ref: str, exceptions: dict[str, dict] | None = None,
) -> list[str]:
    """Allow new audit files once; tolerate only exact trusted legacy commit exceptions."""
    exceptions = exceptions or {}
    commits = git_output(
        "rev-list", "--reverse", "--topo-order", f"{base_ref}..HEAD"
    ).splitlines()
    first_added_commit: dict[str, str] = {}
    seen_exception_commits: dict[str, set[str]] = {
        path: set() for path in exceptions
    }
    errors: list[str] = []
    for commit in commits:
        parent_line = git_output("rev-list", "--parents", "-n", "1", commit).split()
        if len(parent_line) > 1:
            raw_changes = git_output(
                "diff", "--name-status", "--no-renames", parent_line[1], commit
            )
        else:
            raw_changes = git_output(
                "diff-tree", "--root", "--no-commit-id", "--name-status",
                "-r", "--no-renames", commit,
            )
        for status, path in parse_name_status(raw_changes):
            normalized = normalize_repo_path(path)
            if not is_protected_audit_path(normalized):
                continue
            if status.startswith("A"):
                if normalized not in first_added_commit:
                    first_added_commit[normalized] = commit
                else:
                    errors.append(f"{path}: audit/evidence path was added more than once")
                continue
            original_commit = first_added_commit.get(normalized)
            exception = exceptions.get(normalized)
            if (
                status.startswith("M")
                and exception
                and original_commit == exception["initial_addition_commit"]
                and commit in exception["permitted_modification_commits"]
            ):
                seen_exception_commits[normalized].add(commit)
                continue
            if original_commit:
                errors.append(
                    f"{path}: audit/evidence file added in {original_commit[:12]} "
                    f"was changed again in {commit[:12]}; new audit records must be "
                    "complete in their first commit. Add corrections as a new dated file."
                )
            elif status.startswith("D"):
                errors.append(f"{path}: audit/evidence deletion is prohibited")

    for path, exception in exceptions.items():
        if path not in first_added_commit:
            continue
        if first_added_commit[path] != exception["initial_addition_commit"]:
            errors.append(
                f"{path}: legacy exception initial-addition commit does not match trusted Base policy"
            )
        expected_commits = exception["permitted_modification_commits"]
        if seen_exception_commits[path] != expected_commits:
            errors.append(
                f"{path}: legacy exception commit set mismatch; "
                f"expected {sorted(expected_commits)}, saw {sorted(seen_exception_commits[path])}"
            )
        actual_digest = blob_sha(path)
        if actual_digest != exception["final_content_sha256"]:
            errors.append(
                f"{path}: final content SHA-256 does not match trusted legacy exception pin"
            )
    return errors

def blob_sha(path: str) -> str | None:
    candidate = ROOT / normalize_repo_path(path)
    if not candidate.is_file():
        return None
    return hashlib.sha256(candidate.read_bytes()).hexdigest()


def check_change_impact(changes: list[tuple[str, str]]) -> list[str]:
    changed = {normalize_repo_path(path) for _status, path in changes}
    errors: list[str] = []
    for source, required_docs in CHANGE_IMPACT_RULES.items():
        if source in changed:
            missing = [path for path in required_docs if path not in changed]
            if missing:
                errors.append(
                    f"{source}: source contract changed without required documentation update: "
                    + ", ".join(missing)
                )
    return errors


def lint_repository(base_ref: str | None = None) -> list[str]:
    errors: list[str] = []
    markdown_files = sorted(
        path for path in ROOT.rglob("*.md")
        if ".git" not in path.parts and ".venv" not in path.parts
    )
    for path in markdown_files:
        relative = path.relative_to(ROOT).as_posix()
        if not relative.startswith("docs/audit/"):
            content = path.read_text(encoding="utf-8")
            errors.extend(find_broken_links(Path(relative), content))
            errors.extend(find_broken_anchors(Path(relative), content))
            errors.extend(find_duplicate_numbered_headings(content, relative))
    if base_ref:
        try:
            changes = changed_paths(base_ref)
            history_base = audit_history_base_ref(base_ref)
            legacy_exceptions = load_legacy_history_exceptions(base_ref)
            errors.extend(check_new_audit_file_history(history_base, legacy_exceptions))
            allowlist = load_allowlist(base_ref)
            hashes = {
                normalize_repo_path(path): digest for _status, path in changes
                if is_protected_audit_path(path)
                if (digest := blob_sha(path)) is not None
            }
            errors.extend(check_protected_history_changes(changes, allowlist, hashes))
            errors.extend(check_bootstrap_allowlist(base_ref))
            errors.extend(check_change_impact(changes))
        except (subprocess.CalledProcessError, RuntimeError, ValueError, json.JSONDecodeError) as exc:
            errors.append(f"history/change-impact check failed: {exc}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-ref", help="trusted Git ref used for history and change-impact checks")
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
