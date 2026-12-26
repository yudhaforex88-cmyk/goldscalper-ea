"""Canonical GoldScalper parameter fingerprint (GS-PARAM-HASH-V1)."""
from __future__ import annotations
import argparse
import hashlib
from decimal import Decimal, InvalidOperation
from pathlib import Path

NON_OPTIMIZED_PROVENANCE_INPUTS = frozenset(
    {"InpHistorySource", "InpTesterModel"}
)

PARAMETERS = (
    ("FractalLeftH1", "InpFractalLeftH1", 0),
    ("FractalRightH1", "InpFractalRightH1", 0),
    ("FractalLeftM5", "InpFractalLeftM5", 0),
    ("FractalRightM5", "InpFractalRightM5", 0),
    ("MinSwingH1Atr", "InpMinSwingH1Atr", 2),
    ("MinSwingM5Atr", "InpMinSwingM5Atr", 2),
    ("BreakBufferAtr", "InpBreakBufferAtr", 2),
    ("ScoreThreshold", "InpScoreThreshold", 0),
    ("MinRR", "InpMinRR", 2),
    ("SLBufferAtr", "InpSLBufferAtr", 2),
    ("NewsSLFactor", "InpNewsSLFactor", 2),
)
DEFAULT_CONSTANTS_HASH = "CONST_V1"
DEFAULT_EA_VERSION = "1.1.0"
DEFAULT_FRACTAL_VERSION = "PF-0.1.0"

def _decode_set_text(raw: bytes) -> str:
    """Decode supported MT5 .set encodings without lossy fallback."""
    if raw.startswith(b"\xff\xfe"):
        try:
            return raw.decode("utf-16")
        except UnicodeDecodeError as exc:
            raise ValueError("invalid UTF-16 LE .set file") from exc

    if raw.startswith(b"\xfe\xff"):
        raise ValueError(
            "unsupported .set encoding: UTF-16 BE; supported encodings are "
            "UTF-8 (optional BOM) and UTF-16 LE with BOM"
        )

    if b"\x00" in raw:
        raise ValueError(
            "unsupported .set encoding: UTF-16 requires a UTF-16 LE BOM"
        )

    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError(
            "invalid or unsupported .set encoding; supported encodings are "
            "UTF-8 (optional BOM) and UTF-16 LE with BOM"
        ) from exc


def read_set(path: str | Path) -> dict[str, str]:
    """Read supported MT5 .set keys; exclude known provenance from the optimized vector."""
    values: dict[str, str] = {}
    aliases = {alias: key for key, alias, _ in PARAMETERS}
    aliases.update({key: key for key, _, _ in PARAMETERS})
    text = _decode_set_text(Path(path).read_bytes())
    seen: dict[str, tuple[str, int]] = {}
    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith((";", "#")) or "=" not in line:
            continue
        name, raw_value = line.split("=", 1)
        source_name = name.strip()
        key = aliases.get(source_name)
        if key:
            if key in seen:
                first_name, first_line = seen[key]
                raise ValueError(
                    f"{Path(path).name}:{line_number}: duplicate optimized parameter "
                    f"{key}; first occurrence: {first_name} at line {first_line}; "
                    f"duplicate occurrence: {source_name} at line {line_number}"
                )
            seen[key] = (source_name, line_number)
            values[key] = raw_value.split("||", 1)[0].strip()
        elif source_name in NON_OPTIMIZED_PROVENANCE_INPUTS:
            # Recognized run provenance is accepted but never enters param_hash.
            continue
        else:
            raise ValueError(
                f"{Path(path).name}:{line_number}: unknown .set key "
                f"{source_name!r}; expected an optimized parameter or known "
                "provenance input"
            )
    return values

def canonical_payload(values: dict[str, str], constants_hash: str = DEFAULT_CONSTANTS_HASH,
                      ea_version: str = DEFAULT_EA_VERSION,
                      fractal_version: str = DEFAULT_FRACTAL_VERSION) -> str:
    """Serialize the exact shared MQL5/Python payload; no locale dependence."""
    if not constants_hash or not ea_version or not fractal_version:
        raise ValueError("hash/version provenance fields must be non-empty")
    lines = ["GS-PARAM-HASH-V1"]
    for key, _alias, digits in PARAMETERS:
        if key not in values:
            raise ValueError(f"missing optimized parameter: {key}")
        try:
            number = Decimal(str(values[key]))
        except InvalidOperation as exc:
            raise ValueError(f"invalid decimal for {key}: {values[key]}") from exc
        if not number.is_finite():
            raise ValueError(f"non-finite decimal for {key}")
        if digits == 0:
            if number != number.to_integral_value():
                raise ValueError(f"{key} must be an integer")
            rendered = str(int(number))
        else:
            rendered = f"{number:.{digits}f}"
        lines.append(f"{key}={rendered}")
    lines.extend((f"constants_hash={constants_hash}", f"ea_version={ea_version}",
                  f"fractal_version={fractal_version}"))
    return "\n".join(lines) + "\n"

def calculate_param_hash(values: dict[str, str], constants_hash: str = DEFAULT_CONSTANTS_HASH,
                         ea_version: str = DEFAULT_EA_VERSION,
                         fractal_version: str = DEFAULT_FRACTAL_VERSION) -> str:
    return hashlib.sha256(canonical_payload(values, constants_hash, ea_version,
                                            fractal_version).encode("utf-8")).hexdigest()

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("set_file", type=Path)
    parser.add_argument("--constants-hash", default=DEFAULT_CONSTANTS_HASH)
    parser.add_argument("--ea-version", default=DEFAULT_EA_VERSION)
    parser.add_argument("--fractal-version", default=DEFAULT_FRACTAL_VERSION)
    args = parser.parse_args()
    print(calculate_param_hash(read_set(args.set_file), args.constants_hash,
                               args.ea_version, args.fractal_version))

if __name__ == "__main__":
    main()
