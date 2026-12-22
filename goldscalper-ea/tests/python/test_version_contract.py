from pathlib import Path
import re

import pytest

ROOT = Path(__file__).parents[2]


def mql5_market_version(project_version: str) -> str:
    """Map SemVer MAJOR.MINOR.PATCH to MQL5 Market MAJOR.MINORPATCH."""
    match = re.fullmatch(
        r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-[0-9A-Za-z.-]+)?",
        project_version,
    )
    if not match:
        raise ValueError(f"invalid project version: {project_version}")

    major, minor, patch = (int(part) for part in match.groups())
    if major < 1 or minor > 9 or patch > 99:
        raise ValueError(
            "MQL5 Market mapping requires MAJOR >= 1, MINOR <= 9, PATCH <= 99"
        )
    return f"{major}.{minor * 100 + patch:03d}"


def test_ea_version_mirrors_and_mql5_property_mapping() -> None:
    canonical = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    constants = (
        ROOT / "src/MQL5/Include/GoldScalper/Config/Constants.mqh"
    ).read_text(encoding="utf-8")
    entrypoint = (
        ROOT / "src/MQL5/Experts/GoldScalper/GoldScalper.mq5"
    ).read_text(encoding="utf-8")
    python_tool = (ROOT / "tools/param_hash.py").read_text(encoding="utf-8")

    macro = re.search(r'#define\s+GS_EA_VERSION\s+"([^"]+)"', constants)
    property_version = re.search(r'^#property\s+version\s+"([^"]+)"', entrypoint, re.M)
    fractal_macro = re.search(r'#define\s+GS_FRACTAL_VERSION\s+"([^"]+)"', constants)
    python_defaults = re.search(
        r'^DEFAULT_EA_VERSION,\s*DEFAULT_FRACTAL_VERSION\s*=\s*"([^"]+)",\s*"([^"]+)"',
        python_tool,
        re.M,
    )

    assert macro and macro.group(1) == canonical
    assert fractal_macro
    assert python_defaults and python_defaults.group(1) == canonical
    assert python_defaults.group(2) == fractal_macro.group(1)
    assert property_version
    assert property_version.group(1) == mql5_market_version(canonical)


@pytest.mark.parametrize(
    ("project_version", "expected"),
    [
        ("1.0.0", "1.000"),
        ("1.1.0", "1.100"),
        ("1.1.7", "1.107"),
        ("1.9.99", "1.999"),
    ],
)
def test_mql5_market_version_mapping(project_version: str, expected: str) -> None:
    assert mql5_market_version(project_version) == expected


@pytest.mark.parametrize("project_version", ["0.1.0", "1.10.0", "1.1.100", "01.1.0"])
def test_rejects_unsupported_mql5_market_version_mapping(project_version: str) -> None:
    with pytest.raises(ValueError):
        mql5_market_version(project_version)
