from decimal import Decimal
from pathlib import Path
import pytest
from tools.param_hash import (
    HASH_TEST_VECTORS,
    PARAMETERS,
    _scaled_integer,
    calculate_param_hash,
    canonical_payload,
    read_set,
)

ROOT = Path(__file__).parents[2]
FIXTURES = ROOT / "tests" / "fixtures" / "param_hash"
EXPECTED = {
    f"case_{index:02d}.set": expected
    for index, (_values, expected) in enumerate(HASH_TEST_VECTORS, start=1)
}

@pytest.mark.parametrize(("filename", "expected"), EXPECTED.items())
def test_five_golden_set_hashes(filename: str, expected: str) -> None:
    values = read_set(FIXTURES / filename)
    vector_index = int(filename.removeprefix("case_").removesuffix(".set")) - 1
    shared_values, shared_expected = HASH_TEST_VECTORS[vector_index]
    assert tuple(Decimal(values[key]) for key, _alias, _scale, _integer in PARAMETERS) == tuple(
        Decimal(value) for value in shared_values
    )
    assert expected == shared_expected
    assert calculate_param_hash(values) == expected

def test_read_set_preserves_off_grid_step_value_without_rounding() -> None:
    values = read_set(FIXTURES / "case_05.set")
    assert values["MinSwingM5Atr"] == "0.25"
    assert calculate_param_hash(values) == EXPECTED["case_05.set"]


def test_hash_is_independent_of_set_line_order() -> None:
    values = read_set(FIXTURES / "case_01.set")
    assert calculate_param_hash(values) == calculate_param_hash(dict(reversed(list(values.items()))))

def test_hash_changes_when_parameter_changes() -> None:
    values = read_set(FIXTURES / "case_01.set")
    values["MinRR"] = "1.0"
    assert calculate_param_hash(values) != EXPECTED["case_01.set"]

def test_hash_excludes_provenance_inputs(tmp_path: Path) -> None:
    source = (FIXTURES / "case_01.set").read_text(encoding="utf-8")
    first = tmp_path / "first.set"
    second = tmp_path / "second.set"
    first.write_text(
        "InpHistorySource=MT5_TERMINAL_CACHE\nInpTesterModel=UNSPECIFIED\n" + source,
        encoding="utf-8",
    )
    second.write_text(
        "InpHistorySource=EXTERNAL_TICKS\nInpTesterModel=EVERY_TICK\n" + source,
        encoding="utf-8",
    )
    assert calculate_param_hash(read_set(first)) == calculate_param_hash(read_set(second))


def test_canonical_payload_is_v2_scaled_integer_only() -> None:
    values = read_set(FIXTURES / "case_05.set")
    assert canonical_payload(values) == (
        "GS-PARAM-HASH-V2\n"
        "FractalLeftH1=4\n"
        "FractalRightH1=3\n"
        "FractalLeftM5=2\n"
        "FractalRightM5=2\n"
        "MinSwingH1Atr=12\n"
        "MinSwingM5Atr=25\n"
        "BreakBufferAtr=10\n"
        "ScoreThreshold=50\n"
        "MinRR=12\n"
        "SLBufferAtr=35\n"
        "NewsSLFactor=7\n"
    )


def test_scaled_value_accepts_one_ulp_representation_error() -> None:
    assert _scaled_integer("0.14", 100, "MinSwingM5Atr") == 14


def test_scaled_value_rejects_more_than_one_ulp() -> None:
    with pytest.raises(ValueError, match="exceeds 1 ULP"):
        _scaled_integer("0.14000000000000003", 100, "MinSwingM5Atr")


def test_scaled_value_rejects_negative_zero() -> None:
    with pytest.raises(ValueError, match="negative zero"):
        _scaled_integer("-0.0", 100, "MinSwingM5Atr")


@pytest.mark.parametrize("raw", ["NaN", "Infinity", "-Infinity"])
def test_scaled_value_rejects_non_finite(raw: str) -> None:
    with pytest.raises(ValueError, match="finite"):
        _scaled_integer(raw, 100, "MinSwingM5Atr")


def test_integer_parameter_rejects_fractional_value() -> None:
    values = read_set(FIXTURES / "case_01.set")
    values["FractalLeftH1"] = "4.5"
    with pytest.raises(ValueError, match="must be an integer"):
        canonical_payload(values)

def test_missing_parameter_is_rejected() -> None:
    values = read_set(FIXTURES / "case_01.set")
    values.pop("MinRR")
    with pytest.raises(ValueError, match="missing optimized parameter"):
        calculate_param_hash(values)

def test_read_set_supports_utf8_with_bom(tmp_path: Path) -> None:
    path = tmp_path / "utf8_bom.set"
    text = "InpFractalLeftH1=4" + chr(13) + chr(10)
    path.write_bytes(bytes.fromhex("efbbbf") + text.encode("utf-8"))
    assert read_set(path) == {"FractalLeftH1": "4"}


def test_read_set_supports_utf16_le_bom(tmp_path: Path) -> None:
    path = tmp_path / "utf16_le.set"
    text = "InpFractalLeftH1=4" + chr(13) + chr(10)
    path.write_bytes(text.encode("utf-16"))
    assert read_set(path) == {"FractalLeftH1": "4"}


def test_read_set_rejects_utf16_be_bom(tmp_path: Path) -> None:
    path = tmp_path / "utf16_be.set"
    text = "InpFractalLeftH1=4" + chr(13) + chr(10)
    path.write_bytes(bytes.fromhex("feff") + text.encode("utf-16-be"))
    with pytest.raises(ValueError, match="UTF-16 BE"):
        read_set(path)


def test_read_set_rejects_utf16_without_bom(tmp_path: Path) -> None:
    path = tmp_path / "utf16_no_bom.set"
    text = "InpFractalLeftH1=4" + chr(13) + chr(10)
    path.write_bytes(text.encode("utf-16-le"))
    with pytest.raises(ValueError, match="UTF-16 requires"):
        read_set(path)


def test_read_set_rejects_invalid_utf8(tmp_path: Path) -> None:
    path = tmp_path / "invalid_utf8.set"
    path.write_bytes(bytes([0xFF]))
    with pytest.raises(ValueError, match="invalid or unsupported .set encoding"):
        read_set(path)

@pytest.mark.parametrize(
    ("source", "first_name", "duplicate_name"),
    [
        (
            "InpFractalLeftH1=4\nInpFractalLeftH1=5\n",
            "InpFractalLeftH1",
            "InpFractalLeftH1",
        ),
        (
            "InpFractalLeftH1=4\nFractalLeftH1=4\n",
            "InpFractalLeftH1",
            "FractalLeftH1",
        ),
    ],
)
def test_read_set_rejects_duplicate_optimized_keys(
    tmp_path: Path,
    source: str,
    first_name: str,
    duplicate_name: str,
) -> None:
    path = tmp_path / "duplicate.set"
    path.write_text(source, encoding="utf-8")

    with pytest.raises(ValueError, match="duplicate optimized parameter") as exc_info:
        read_set(path)

    message = str(exc_info.value)
    assert "duplicate.set:2" in message
    assert "FractalLeftH1" in message
    assert f"{first_name} at line 1" in message
    assert f"{duplicate_name} at line 2" in message

@pytest.mark.parametrize("unknown_key", ["InpUnknownSwitch", "UnexpectedSetting"])
def test_read_set_rejects_unknown_assignment_keys(
    tmp_path: Path,
    unknown_key: str,
) -> None:
    path = tmp_path / "unknown.set"
    path.write_text(
        f"InpFractalLeftH1=4\n{unknown_key}=1\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="unknown .set key") as exc_info:
        read_set(path)

    message = str(exc_info.value)
    assert "unknown.set:2" in message
    assert unknown_key in message


def test_read_set_accepts_known_provenance_inputs_without_adding_them_to_vector(
    tmp_path: Path,
) -> None:
    path = tmp_path / "known_provenance.set"
    path.write_text(
        "InpHistorySource=MT5_TERMINAL_CACHE\n"
        "InpTesterModel=UNSPECIFIED\n"
        "InpFractalLeftH1=4\n",
        encoding="utf-8",
    )

    assert read_set(path) == {"FractalLeftH1": "4"}
