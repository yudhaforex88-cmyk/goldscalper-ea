from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

import lint_docs  # noqa: E402


def test_nested_local_markdown_links_resolve_from_source_directory(tmp_path: Path) -> None:
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "target.md").write_text("# target\n", encoding="utf-8")
    source = docs / "guide.md"
    errors = lint_docs.find_broken_links(
        source,
        "[valid](target.md)\n[anchor](#section)\n[external](https://example.com)",
        tmp_path,
    )
    assert errors == []


def test_broken_nested_link_is_reported(tmp_path: Path) -> None:
    docs = tmp_path / "docs"
    docs.mkdir()
    source = docs / "guide.md"
    errors = lint_docs.find_broken_links(
        source,
        "[missing](../missing/file.md)",
        tmp_path,
    )
    assert len(errors) == 1
    assert "broken local link" in errors[0]


def test_fenced_code_links_are_ignored() -> None:
    fence = chr(96) * 3
    markdown = (
        "Real [valid](docs/target.md).\n"
        + fence + "markdown\n"
        + "[example](does-not-exist.md)\n"
        + fence + "\n"
        + fence + "text\n"
        + "[other](also-missing.md)\n"
        + fence + "\n"
    )
    assert lint_docs.extract_local_targets(markdown) == ["docs/target.md"]


def test_external_and_anchor_only_links_are_ignored() -> None:
    markdown = (
        "[web](https://example.com/page) "
        "[mail](mailto:test@example.com) "
        "[anchor](#section) "
        "[relative](guide.md#section)"
    )
    assert lint_docs.extract_local_targets(markdown) == ["guide.md"]


def test_duplicate_numbered_section_is_reported_but_plain_heading_is_allowed() -> None:
    markdown = """# Document
## 8.4 First
### 8.4 Second
## Purpose
## Purpose
## 8.5 Next
"""
    errors = lint_docs.find_duplicate_numbered_headings(markdown, "sample.md")
    assert len(errors) == 1
    assert "duplicate numbered section 8.4" in errors[0]
    assert "first declared at line 2" in errors[0]


def test_numbered_headings_inside_fences_are_ignored() -> None:
    fence = chr(96) * 3
    markdown = (
        "## 1. Actual\n" + fence + "markdown\n"
        + "## 1. Example\n" + fence + "\n"
        + "## 2. Next\n"
    )
    assert lint_docs.find_duplicate_numbered_headings(markdown) == []


def test_protected_audit_paths_are_detected() -> None:
    assert lint_docs.is_protected_audit_path(
        "goldscalper-ea/docs/audit/independent-audit-report-2026-12-22.md"
    )
    assert lint_docs.is_protected_audit_path(
        "goldscalper-ea/docs/audit/evidence/MT5-build.md"
    )
    assert lint_docs.is_protected_audit_path(
        "goldscalper-ea/docs/audit/remediation-addendum-pr5-g22.md"
    )
    assert not lint_docs.is_protected_audit_path("goldscalper-ea/docs/README.md")


def test_exact_hash_pinned_restoration_is_allowed() -> None:
    path = "goldscalper-ea/docs/audit/independent-audit-report-2026-12-22-g22.md"
    allowed = {"docs/audit/independent-audit-report-2026-12-22-g22.md": "abc123"}
    hashes = {"docs/audit/independent-audit-report-2026-12-22-g22.md": "abc123"}
    assert lint_docs.check_protected_history_changes([("M", path)], allowed, hashes) == []


def test_changed_historical_audit_record_is_blocked() -> None:
    path = "goldscalper-ea/docs/audit/independent-audit-report-2026-12-22-g22.md"
    allowed = {"docs/audit/independent-audit-report-2026-12-22-g22.md": "abc123"}
    hashes = {"docs/audit/independent-audit-report-2026-12-22-g22.md": "different"}
    errors = lint_docs.check_protected_history_changes([("M", path)], allowed, hashes)
    assert len(errors) == 1
    assert "append-only" in errors[0]


def test_deleted_historical_evidence_is_blocked() -> None:
    path = "goldscalper-ea/docs/audit/evidence/MT5-build.md"
    assert lint_docs.check_protected_history_changes([("D", path)], {}, {})


def test_new_audit_record_is_allowed() -> None:
    path = "goldscalper-ea/docs/audit/independent-audit-report-2026-12-23.md"
    assert lint_docs.check_protected_history_changes([("A", path)], {}, {}) == []


def test_allowlist_cannot_be_modified_after_creation() -> None:
    path = "goldscalper-ea/docs/audit/immutable-history-allowlist.json"
    errors = lint_docs.check_protected_history_changes([("M", path)], {}, {})
    assert len(errors) == 1
    assert "allowlist cannot be modified" in errors[0]


def test_name_status_parser_handles_simple_changes() -> None:
    assert lint_docs.parse_name_status("M\tdocs/readme.md\nA\tdocs/new.md\n") == [
        ("M", "docs/readme.md"),
        ("A", "docs/new.md"),
    ]


def test_reference_style_link_is_extracted() -> None:
    markdown = "[guide][guide]\n\n[guide]: docs/guide.md\n"
    assert lint_docs.extract_local_targets(markdown) == ["docs/guide.md"]


def test_all_files_under_audit_are_protected() -> None:
    errors = lint_docs.check_protected_history_changes(
        [("M", "goldscalper-ea/docs/audit/evidence/runtime.log")], {}, {}
    )
    assert len(errors) == 1
    assert "append-only" in errors[0]


def test_writer_change_requires_csv_schema_documentation() -> None:
    source = "goldscalper-ea/src/MQL5/Include/GoldScalper/Logging/CsvWriter.mqh"
    errors = lint_docs.check_change_impact([("M", source)])
    assert len(errors) == 1
    assert "docs/csv-schema.md" in errors[0]
    assert lint_docs.check_change_impact([
        ("M", source), ("M", "goldscalper-ea/docs/csv-schema.md")
    ]) == []


def _git(root: Path, *args: str) -> str:
    import subprocess
    result = subprocess.run(
        ["git", *args], cwd=root, check=True, capture_output=True, text=True
    )
    return result.stdout.strip()


def _sha256(path: Path) -> str:
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_bootstrap_allowlist_cannot_self_authorize_in_same_pr(
    tmp_path: Path, monkeypatch
) -> None:
    import json

    audit = tmp_path / "docs" / "audit"
    audit.mkdir(parents=True)
    report = audit / "report.md"
    report.write_text("historical baseline\n", encoding="utf-8")
    _git(tmp_path, "init")
    _git(tmp_path, "config", "user.name", "test")
    _git(tmp_path, "config", "user.email", "test@example.invalid")
    _git(tmp_path, "add", ".")
    _git(tmp_path, "commit", "-m", "base without allowlist")
    base = _git(tmp_path, "rev-parse", "HEAD")
    original_sha = _sha256(report)
    allowlist_path = audit / "immutable-history-allowlist.json"
    monkeypatch.setattr(lint_docs, "ROOT", tmp_path)
    monkeypatch.setattr(lint_docs, "ALLOWLIST_PATH", allowlist_path)
    monkeypatch.setattr(
        lint_docs, "BOOTSTRAP_ALLOWLIST",
        {"docs/audit/report.md": original_sha},
    )

    report.write_text("rewritten historical baseline\n", encoding="utf-8")
    rewritten_sha = _sha256(report)
    allowlist_path.write_text(json.dumps({
        "version": 1,
        "restorations": [{"path": "docs/audit/report.md", "blob_sha": rewritten_sha}],
    }), encoding="utf-8")

    trusted = lint_docs.load_allowlist(base)
    assert trusted == {"docs/audit/report.md": original_sha}
    errors = lint_docs.check_protected_history_changes(
        [("M", "docs/audit/report.md")],
        trusted,
        {"docs/audit/report.md": rewritten_sha},
    )
    assert errors
    assert lint_docs.check_bootstrap_allowlist(base)


def test_existing_allowlist_is_loaded_from_base_not_candidate_tree(
    tmp_path: Path, monkeypatch
) -> None:
    import json

    audit = tmp_path / "docs" / "audit"
    audit.mkdir(parents=True)
    report = audit / "report.md"
    report.write_text("original\n", encoding="utf-8")
    # The allowlist pins SHA-256 of file bytes, not Git's SHA-1 object ID.
    _git(tmp_path, "init")
    _git(tmp_path, "config", "user.name", "test")
    _git(tmp_path, "config", "user.email", "test@example.invalid")
    _git(tmp_path, "add", ".")
    original_sha = _sha256(report)
    allowlist_path = audit / "immutable-history-allowlist.json"
    allowlist_path.write_text(json.dumps({
        "version": 1,
        "restorations": [{"path": "docs/audit/report.md", "blob_sha": original_sha}],
    }), encoding="utf-8")
    _git(tmp_path, "add", ".")
    _git(tmp_path, "commit", "-m", "base with allowlist")
    base = _git(tmp_path, "rev-parse", "HEAD")

    monkeypatch.setattr(lint_docs, "ROOT", tmp_path)
    monkeypatch.setattr(lint_docs, "ALLOWLIST_PATH", allowlist_path)
    report.write_text("attacker rewrite\n", encoding="utf-8")
    rewritten_sha = _sha256(report)
    allowlist_path.write_text(json.dumps({
        "version": 1,
        "restorations": [{"path": "docs/audit/report.md", "blob_sha": rewritten_sha}],
    }), encoding="utf-8")

    trusted = lint_docs.load_allowlist(base)
    assert trusted == {"docs/audit/report.md": original_sha}
    errors = lint_docs.check_protected_history_changes(
        [("M", "docs/audit/report.md"),
         ("M", "docs/audit/immutable-history-allowlist.json")],
        trusted,
        {"docs/audit/report.md": rewritten_sha},
    )
    assert len(errors) == 2



def _init_history_repo(root: Path) -> str:
    root.mkdir(parents=True, exist_ok=True)
    _git(root, "init")
    _git(root, "config", "user.name", "test")
    _git(root, "config", "user.email", "test@example.invalid")
    (root / "README.md").write_text("# test\n", encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "commit", "-m", "trusted base")
    return _git(root, "rev-parse", "HEAD")


def test_new_audit_file_added_once_is_allowed_in_commit_history(
    tmp_path: Path, monkeypatch
) -> None:
    base = _init_history_repo(tmp_path)
    monkeypatch.setattr(lint_docs, "ROOT", tmp_path)
    evidence = tmp_path / "docs" / "audit" / "evidence" / "runtime.log"
    evidence.parent.mkdir(parents=True)
    evidence.write_text("complete evidence\n", encoding="utf-8")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-m", "add immutable evidence")

    assert lint_docs.check_new_audit_file_history(base) == []


def test_new_audit_file_modified_in_later_commit_is_blocked(
    tmp_path: Path, monkeypatch
) -> None:
    base = _init_history_repo(tmp_path)
    monkeypatch.setattr(lint_docs, "ROOT", tmp_path)
    evidence = tmp_path / "docs" / "audit" / "evidence" / "runtime.log"
    evidence.parent.mkdir(parents=True)
    evidence.write_text("first committed version\n", encoding="utf-8")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-m", "add evidence")

    evidence.write_text("rewritten after addition\n", encoding="utf-8")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-m", "rewrite evidence")

    errors = lint_docs.check_new_audit_file_history(base)
    assert len(errors) == 1
    assert "was changed again" in errors[0]
    assert "runtime.log" in errors[0]
