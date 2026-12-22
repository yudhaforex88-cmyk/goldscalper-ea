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
