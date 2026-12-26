from __future__ import annotations

import sys

import pytest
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


def _make_legacy_audit_history(root: Path, monkeypatch):
    base = _init_history_repo(root)
    monkeypatch.setattr(lint_docs, "ROOT", root)
    report = root / "docs" / "audit" / "legacy-report.md"
    report.parent.mkdir(parents=True)
    report.write_text("initial report\\n", encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "commit", "-m", "add historical audit report")
    initial = _git(root, "rev-parse", "HEAD")

    report.write_text("historical erratum\\n", encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "commit", "-m", "append historical erratum")
    edit_one = _git(root, "rev-parse", "HEAD")

    report.write_text("owner handoff\\n", encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "commit", "-m", "append owner handoff")
    edit_two = _git(root, "rev-parse", "HEAD")
    return base, report, initial, edit_one, edit_two


def _legacy_exception(report: Path, initial: str, edit_one: str, edit_two: str):
    return {
        "docs/audit/legacy-report.md": {
            "initial_addition_commit": initial,
            "permitted_modification_commits": {edit_one, edit_two},
            "final_content_sha256": _sha256(report),
        }
    }


def test_exact_legacy_commits_and_final_digest_are_allowed(tmp_path: Path, monkeypatch) -> None:
    base, report, initial, edit_one, edit_two = _make_legacy_audit_history(tmp_path, monkeypatch)
    exceptions = _legacy_exception(report, initial, edit_one, edit_two)
    assert lint_docs.check_new_audit_file_history(base, exceptions) == []


def test_unlisted_commit_touching_legacy_path_is_rejected(tmp_path: Path, monkeypatch) -> None:
    base, report, initial, edit_one, edit_two = _make_legacy_audit_history(tmp_path, monkeypatch)
    report.write_text("unapproved later edit\\n", encoding="utf-8")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-m", "unapproved later edit")
    exceptions = _legacy_exception(report, initial, edit_one, edit_two)
    errors = lint_docs.check_new_audit_file_history(base, exceptions)
    assert errors
    assert any("was changed again" in error for error in errors)


def test_legacy_exception_rejects_wrong_final_content_digest(tmp_path: Path, monkeypatch) -> None:
    base, report, initial, edit_one, edit_two = _make_legacy_audit_history(tmp_path, monkeypatch)
    exceptions = _legacy_exception(report, initial, edit_one, edit_two)
    exceptions["docs/audit/legacy-report.md"]["final_content_sha256"] = "0" * 64
    errors = lint_docs.check_new_audit_file_history(base, exceptions)
    assert any("final content SHA-256" in error for error in errors)


def test_legacy_exception_never_allows_deletion(tmp_path: Path, monkeypatch) -> None:
    base, report, initial, edit_one, edit_two = _make_legacy_audit_history(tmp_path, monkeypatch)
    exceptions = _legacy_exception(report, initial, edit_one, edit_two)
    report.unlink()
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-m", "delete historical audit report")
    errors = lint_docs.check_new_audit_file_history(base, exceptions)
    assert errors
    assert any("changed again" in error or "deletion is prohibited" in error for error in errors)


def test_unrelated_audit_file_modification_remains_blocked(tmp_path: Path, monkeypatch) -> None:
    base = _init_history_repo(tmp_path)
    monkeypatch.setattr(lint_docs, "ROOT", tmp_path)
    report = tmp_path / "docs" / "audit" / "other-report.md"
    report.parent.mkdir(parents=True)
    report.write_text("initial\\n", encoding="utf-8")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-m", "add unrelated audit report")
    report.write_text("modified\\n", encoding="utf-8")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-m", "modify unrelated audit report")
    errors = lint_docs.check_new_audit_file_history(base)
    assert len(errors) == 1
    assert "other-report.md" in errors[0]


def test_legacy_exception_manifest_is_loaded_only_from_trusted_base(
    tmp_path: Path, monkeypatch
) -> None:
    import json

    base = _init_history_repo(tmp_path)
    monkeypatch.setattr(lint_docs, "ROOT", tmp_path)
    manifest = tmp_path / "docs" / "audit" / "legacy-history-exceptions-2026-12-25.json"
    manifest.parent.mkdir(parents=True)
    manifest.write_text(json.dumps({
        "version": 1,
        "exceptions": [{
            "path": "docs/audit/legacy-report.md",
            "initial_addition_commit": "1" * 64,
            "permitted_modification_commits": ["2" * 64],
            "final_content_sha256": "3" * 64,
        }],
    }), encoding="utf-8")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-m", "candidate adds self-authorizing manifest")
    assert lint_docs.load_legacy_history_exceptions(base) == {}


def test_trusted_base_manifest_wins_over_candidate_manifest_edit(
    tmp_path: Path, monkeypatch
) -> None:
    import json

    base = _init_history_repo(tmp_path)
    monkeypatch.setattr(lint_docs, "ROOT", tmp_path)
    manifest = tmp_path / "docs" / "audit" / "legacy-history-exceptions-2026-12-25.json"
    manifest.parent.mkdir(parents=True)
    trusted_payload = {
        "version": 1,
        "exceptions": [{
            "path": "docs/audit/legacy-report.md",
            "initial_addition_commit": "1" * 64,
            "permitted_modification_commits": ["2" * 64],
            "final_content_sha256": "3" * 64,
        }],
    }
    manifest.write_text(json.dumps(trusted_payload), encoding="utf-8")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-m", "add trusted exception manifest")
    base_with_manifest = _git(tmp_path, "rev-parse", "HEAD")

    manifest.write_text(json.dumps({
        "version": 1,
        "exceptions": [{
            "path": "docs/audit/other-report.md",
            "initial_addition_commit": "4" * 64,
            "permitted_modification_commits": ["5" * 64],
            "final_content_sha256": "6" * 64,
        }],
    }), encoding="utf-8")
    loaded = lint_docs.load_legacy_history_exceptions(base_with_manifest)
    assert list(loaded) == ["docs/audit/legacy-report.md"]
    assert loaded["docs/audit/legacy-report.md"]["initial_addition_commit"] == "1" * 64


def test_legacy_exception_manifest_cannot_be_modified_or_deleted() -> None:
    path = "goldscalper-ea/docs/audit/legacy-history-exceptions-2026-12-25.json"
    errors = lint_docs.check_protected_history_changes([("M", path)], {}, {})
    assert len(errors) == 1
    assert "append-only" in errors[0]


def _valid_legacy_manifest_entry(path: str = "docs/audit/legacy-report.md") -> dict:
    return {
        "path": path,
        "initial_addition_commit": "1" * 64,
        "permitted_modification_commits": ["2" * 64],
        "final_content_sha256": "3" * 64,
    }


def test_legacy_exception_manifest_rejects_duplicate_exception_paths() -> None:
    entry = _valid_legacy_manifest_entry()
    with pytest.raises(ValueError, match="duplicate legacy exception path"):
        lint_docs.parse_legacy_history_exceptions({
            "version": 1,
            "exceptions": [entry, dict(entry)],
        })


def test_legacy_exception_manifest_rejects_duplicate_modification_commits() -> None:
    entry = _valid_legacy_manifest_entry()
    entry["permitted_modification_commits"] = ["2" * 64, "2" * 64]
    with pytest.raises(ValueError, match="duplicate or conflicting commits"):
        lint_docs.parse_legacy_history_exceptions({
            "version": 1,
            "exceptions": [entry],
        })


def test_legacy_exception_manifest_rejects_unsupported_version() -> None:
    with pytest.raises(ValueError, match="unsupported legacy history exception manifest version"):
        lint_docs.parse_legacy_history_exceptions({
            "version": 2,
            "exceptions": [],
        })


def test_legacy_exception_manifest_rejects_missing_required_entry_field() -> None:
    entry = _valid_legacy_manifest_entry()
    del entry["final_content_sha256"]
    with pytest.raises(ValueError, match="final_content_sha256"):
        lint_docs.parse_legacy_history_exceptions({
            "version": 1,
            "exceptions": [entry],
        })


def test_legacy_exception_manifest_rejects_missing_exceptions_field() -> None:
    with pytest.raises(ValueError, match="missing required field: exceptions"):
        lint_docs.parse_legacy_history_exceptions({"version": 1})


@pytest.mark.parametrize("value", [None, {}, "1", 2, True, False])
def test_legacy_exception_manifest_rejects_invalid_version_types_and_values(
    value: object,
) -> None:
    with pytest.raises(ValueError, match="unsupported legacy history exception manifest version"):
        lint_docs.parse_legacy_history_exceptions({
            "version": value,
            "exceptions": [],
        })


@pytest.mark.parametrize("value", [None, {}, "not-an-array", 1])
def test_legacy_exception_manifest_rejects_non_array_exceptions_field(
    value: object,
) -> None:
    with pytest.raises(ValueError, match="exceptions.*must be an array"):
        lint_docs.parse_legacy_history_exceptions({
            "version": 1,
            "exceptions": value,
        })


def test_legacy_exception_manifest_rejects_non_object_entries() -> None:
    with pytest.raises(ValueError, match="entry 0 must be an object"):
        lint_docs.parse_legacy_history_exceptions({
            "version": 1,
            "exceptions": ["not-an-object"],
        })


@pytest.mark.parametrize("payload", [[], "not-an-object", None])
def test_legacy_exception_manifest_rejects_non_object_top_level_payload(
    payload: object,
) -> None:
    with pytest.raises(ValueError, match="legacy history exception manifest must be an object"):
        lint_docs.parse_legacy_history_exceptions(payload)
    
@pytest.mark.parametrize(
    "field,value,diagnostic",
    [
        ("path", 123, "field 'path' must be a string"),
        ("initial_addition_commit", 123, "field 'initial_addition_commit' must be a string"),
        (
            "permitted_modification_commits",
            "not-a-list",
            "field 'permitted_modification_commits' must be an array of strings",
        ),
        ("final_content_sha256", [], "field 'final_content_sha256' must be a string"),
    ],
)
def test_legacy_exception_manifest_rejects_malformed_entry_field_types(
    field: str, value: object, diagnostic: str,
) -> None:
    entry = _valid_legacy_manifest_entry()
    entry[field] = value
    with pytest.raises(ValueError, match=diagnostic):
        lint_docs.parse_legacy_history_exceptions({
            "version": 1,
            "exceptions": [entry],
        })


def test_exception_for_report_a_does_not_authorize_report_b(
    tmp_path: Path, monkeypatch,
) -> None:
    base = _init_history_repo(tmp_path)
    monkeypatch.setattr(lint_docs, "ROOT", tmp_path)

    report_b = tmp_path / "docs" / "audit" / "report-b.md"
    report_b.parent.mkdir(parents=True)
    report_b.write_text("initial report B\\n", encoding="utf-8")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-m", "add report B")

    report_b.write_text("modified report B\\n", encoding="utf-8")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-m", "modify report B")

    exceptions_for_report_a = {
        "docs/audit/report-a.md": {
            "initial_addition_commit": "1" * 64,
            "permitted_modification_commits": {"2" * 64},
            "final_content_sha256": "3" * 64,
        }
    }
    errors = lint_docs.check_new_audit_file_history(base, exceptions_for_report_a)
    assert any("report-b.md" in error and "changed again" in error for error in errors)


def test_legacy_exception_manifest_deletion_is_rejected() -> None:
    path = "goldscalper-ea/docs/audit/legacy-history-exceptions-2026-12-25.json"
    errors = lint_docs.check_protected_history_changes([("D", path)], {}, {})
    assert len(errors) == 1
    assert "append-only" in errors[0]
