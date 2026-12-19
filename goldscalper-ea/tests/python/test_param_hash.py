from pathlib import Path
import pytest
from tools.param_hash import calculate_param_hash, read_set

ROOT = Path(__file__).parents[2]
FIXTURES = ROOT / "tests" / "fixtures" / "param_hash"
EXPECTED = {
    "case_01.set": "8f6200edbb91842b9359b7c8dde58b089fe8b506d05322b72a165f338de2dc5d",
    "case_02.set": "1f4363d6ebd239a9a639993c14998f5046bd182511ff96fddfe04a78ec10ce5f",
    "case_03.set": "a509e951892208e1f2f00a94d54c8eb983c1438a7dc89f260673743ee3af005f",
    "case_04.set": "959dc816b70dfb1d11208bdc06caa5fea2ae8fe046fb474dac773d60464e090a",
    "case_05.set": "4169f66b245c7168204da3275550b59cd18782a1184642e4eb46c21f85b2953a",
}

@pytest.mark.parametrize(("filename", "expected"), EXPECTED.items())
def test_five_golden_set_hashes(filename: str, expected: str) -> None:
    assert calculate_param_hash(read_set(FIXTURES / filename)) == expected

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
    assert calculate_param_hash(values, ea_version="0.1.1") != base
    assert calculate_param_hash(values, fractal_version="PF-0.2.0") != base

def test_missing_parameter_is_rejected() -> None:
    values = read_set(FIXTURES / "case_01.set")
    values.pop("MinRR")
    with pytest.raises(ValueError, match="missing optimized parameter"):
        calculate_param_hash(values)
