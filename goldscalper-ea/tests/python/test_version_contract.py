from pathlib import Path
import re

ROOT = Path(__file__).parents[2]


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
    python_default = re.search(r'^DEFAULT_EA_VERSION\s*=\s*"([^"]+)"', python_tool, re.M)

    assert macro and macro.group(1) == canonical
    assert python_default and python_default.group(1) == canonical
    assert property_version

    # MQL5 property version uses a two-component NN.NN form. The canonical
    # SemVer major.minor pair is represented as major + two-digit minor;
    # prerelease/build suffixes remain in VERSION and GS_EA_VERSION.
    semver = re.fullmatch(r"(\d+)\.(\d+)\.\d+(?:-[0-9A-Za-z.-]+)?", canonical)
    assert semver
    expected_property = f"{int(semver.group(1))}.{int(semver.group(2)):02d}"
    assert property_version.group(1) == expected_property
