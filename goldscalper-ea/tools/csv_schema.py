"""Strict validator for versioned G0 CSV files."""
from __future__ import annotations

import csv
from pathlib import Path

G0_SCHEMA_VERSION = "1.1"
G0_PARAM_HASH_VERSION = "GS-PARAM-HASH-V2"
CONFIG_SNAPSHOT_FIELDS = (
    "run_id", "schema_version", "symbol", "timeframe", "ea_version",
    "fractal_version", "param_hash", "logic_hash", "constants_hash",
    "fractal_left_h1", "fractal_right_h1", "fractal_left_m5",
    "fractal_right_m5", "min_swing_h1_atr", "min_swing_m5_atr",
    "break_buffer_atr", "score_threshold", "min_rr", "sl_buffer_atr",
    "news_sl_factor", "history_source", "tester_model", "broker", "server",
    "account_currency", "account_trade_mode", "account_margin_mode",
    "symbol_digits", "point", "tick_size", "tick_value", "param_hash_version",
)
RUN_MANIFEST_FIELDS = (
    "run_id", "schema_version", "symbol", "period", "ea_version",
    "fractal_version", "param_hash", "logic_hash", "constants_hash",
    "tester_model", "history_source", "history_from", "history_to",
    "history_quality_note", "history_gap_count", "log_errors",
    "param_hash_version",
)
EXPECTED_FILES = {
    "config_snapshot_v1_1.csv": CONFIG_SNAPSHOT_FIELDS,
    "run_manifest_v1_1.csv": RUN_MANIFEST_FIELDS,
}


def validate_g0_csv(path: str | Path) -> int:
    """Validate exact G0 schema 1.1 fields and return data-row count."""
    csv_path = Path(path)
    expected = EXPECTED_FILES.get(csv_path.name)
    if expected is None:
        raise ValueError(f"unsupported G0 filename: {csv_path.name}")
    try:
        with csv_path.open("r", encoding="utf-8-sig", newline="") as source:
            reader = csv.reader(source, delimiter=";", strict=True)
            try:
                header = next(reader)
            except StopIteration as exc:
                raise ValueError(f"empty G0 CSV file: {csv_path.name}") from exc
            if tuple(header) != expected:
                raise ValueError(
                    f"header mismatch in {csv_path.name}: expected {len(expected)} ordered fields, got {len(header)}"
                )
            schema_index = header.index("schema_version")
            hash_index = header.index("param_hash_version")
            count = 0
            for line, row in enumerate(reader, start=2):
                if len(row) != len(expected):
                    raise ValueError(f"row {line} column count mismatch: expected {len(expected)}, got {len(row)}")
                if row[schema_index] != G0_SCHEMA_VERSION:
                    raise ValueError(f"row {line} unsupported schema version: {row[schema_index]}")
                if row[hash_index] != G0_PARAM_HASH_VERSION:
                    raise ValueError(f"row {line} param_hash_version mismatch: {row[hash_index]}")
                count += 1
            return count
    except csv.Error as exc:
        raise ValueError(f"invalid CSV syntax in {csv_path.name}: {exc}") from exc
