from pathlib import Path
import re

ROOT = Path(__file__).parents[2]
CSV_WRITER = ROOT / "src/MQL5/Include/GoldScalper/Logging/CsvWriter.mqh"
CONSTANTS = ROOT / "src/MQL5/Include/GoldScalper/Config/Constants.mqh"
SCHEMA_DOC = ROOT / "docs/csv-schema.md"


def _method_section(source: str, method_name: str, next_method: str | None) -> str:
    start = re.search(rf"bool\s+{method_name}\s*\(", source)
    assert start, f"missing writer method: {method_name}"
    if next_method is None:
        return source[start.start():]
    end = re.search(rf"bool\s+{next_method}\s*\(", source[start.end():])
    assert end, f"missing following writer method: {next_method}"
    return source[start.start(): start.end() + end.start()]


def _header_and_row(source: str, method_name: str, next_method: str | None):
    section = _method_section(source, method_name, next_method)
    header_match = re.search(r'string\s+header\s*=\s*"([^"]+)"\s*;', section)
    row_match = re.search(
        r"string\s+row\s*=(.*?);\s*return\s+GS_CsvWriteRow",
        section,
        re.S,
    )
    assert header_match, f"missing header in {method_name}"
    assert row_match, f"missing row expression in {method_name}"
    return header_match.group(1).split(";"), row_match.group(1)


def _documented_fields(document: str, heading: str) -> list[str]:
    match = re.search(
        rf"^###\s+{re.escape(heading)}\s*$([\s\S]*?)(?=^###\s|\Z)",
        document,
        re.M,
    )
    assert match, f"missing documentation section: {heading}"
    return re.findall(
        r"^\|\s*\d+\s*\|\s*([a-z][a-z0-9_]*)\s*\|",
        match.group(1),
        re.M,
    )


def _literal_delimiter_count(row_expression: str) -> int:
    """Count semicolons in source string literals used to construct the row."""
    literals = re.findall(r'"([^"]*)"', row_expression)
    return sum(literal.count(";") for literal in literals)


def test_g0_schema_version_matches_documentation() -> None:
    constants = CONSTANTS.read_text(encoding="utf-8")
    document = SCHEMA_DOC.read_text(encoding="utf-8")
    match = re.search(r'^#define\s+GS_CSV_SCHEMA_G0\s+"([^"]+)"', constants, re.M)

    assert match
    assert match.group(1) == "1.1"
    assert re.search(
        rf"\*\*Versi skema G0 saat ini:\s*{re.escape(match.group(1))}\*\*",
        document,
    )


def test_config_snapshot_header_documentation_and_row_width_match_source() -> None:
    source = CSV_WRITER.read_text(encoding="utf-8")
    document = SCHEMA_DOC.read_text(encoding="utf-8")
    header, row_expression = _header_and_row(
        source, "GS_WriteConfigSnapshot", "GS_WriteRunManifest"
    )

    assert len(header) == 32
    assert _documented_fields(document, "config_snapshot.csv") == header
    assert _literal_delimiter_count(row_expression) == len(header) - 1


def test_run_manifest_header_documentation_and_row_width_match_source() -> None:
    source = CSV_WRITER.read_text(encoding="utf-8")
    document = SCHEMA_DOC.read_text(encoding="utf-8")
    header, row_expression = _header_and_row(
        source, "GS_WriteRunManifest", None
    )

    assert len(header) == 17
    assert _documented_fields(document, "run_manifest.csv") == header
    assert _literal_delimiter_count(row_expression) == len(header) - 1
