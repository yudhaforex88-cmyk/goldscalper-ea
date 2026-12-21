from pathlib import Path
import pytest
from tools.param_hash import calculate_param_hash, read_set

ROOT = Path(__file__).parents[2]
FIXTURES = ROOT / "tests" / "fixtures" / "param_hash"
EXPECTED = {
    "case_01.set": "61f80ed77835ec98d5258503b8560f469c4304f1d5d3768ed2d8aa53111ffccf",
    "case_02.set": "01073f4ef5999d2690116836f5eecaa16025ead178671c91ea354722d16b41c5",
    "case_03.set": "d5f38a646ed2492d9169a1609928b6a05366a5eed589f5cb4d6b8f565934c1ea",
    "case_04.set": "f4461de56c1b2f8325c9ca7d33ab3fa4b570f90ab5f47c9251222d3ec4e68a14",
    "case_05.set": "f6f3e52f6d51ef28916e65aff363edebed2fe4483ead1d024988f886263852c8",
}

@pytest.mark.parametrize(("filename", "expected"), EXPECTED.items())
def test_five_golden_set_hashes(filename: str, expected: str) -> None:
    assert calculate_param_hash(read_set(FIXTURES / filename)) == expected

def test_read_set_preserves_off_grid_step_value_without_rounding() -> None:
    values = read_set(FIXTURES / "case_05.set")
    assert values["MinSwingM5Atr"] == "0.25"
    assert calculate_param_hash(values) == EXPECTED["case_05.set"]


def test_hash_is_independent_of_set_line_order() -> None:
    values = read_set(FIXTURES / "case_01.set")
    assert calculate_param_hash(values) == calculate_param_hash(dict(reversed(list(values.items()))))

def test_hash_changes_when_parameter_changes() -> None:
    values = read_set(FIXTURES / "case_01.set")
    values["MinRR"] = "0.81"
    assert calculate_param_hash(values) != EXPECTED["case_01.set"]

def test_hash_changes_when_constants_or_versions_change() -> None:
    values = read_set(FIXTURES / "case_01.set")
    base = calculate_param_hash(values)
    assert calculate_param_hash(values, constants_hash="CONST_V2") != base
    assert calculate_param_hash(values, ea_version="1.1.1") != base
    assert calculate_param_hash(values, fractal_version="PF-0.2.0") != base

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
