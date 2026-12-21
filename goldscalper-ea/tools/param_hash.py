"""Canonical GoldScalper parameter fingerprint (GS-PARAM-HASH-V2)."""
from __future__ import annotations

import argparse
import hashlib
import math
import re
import struct
from decimal import Decimal, InvalidOperation
from pathlib import Path

NON_OPTIMIZED_PROVENANCE_INPUTS = frozenset(
    {"InpHistorySource", "InpTesterModel"}
)

# The MQL5 include is the single source for scales and shared parity vectors.
CONTRACT_PATH = (
    Path(__file__).resolve().parents[1]
    / "src"
    / "MQL5"
    / "Include"
    / "GoldScalper"
    / "Config"
    / "ParamHashContract.mqh"
)


def _load_shared_contract() -> tuple[str, dict[str, int], tuple[tuple[tuple[str, ...], str], ...]]:
    source = CONTRACT_PATH.read_text(encoding="utf-8")
    version_match = re.search(
        r'^#define GS_PARAM_HASH_VERSION "([^"]+)"$', source, re.MULTILINE
    )
    if version_match is None:
        raise RuntimeError("missing GS_PARAM_HASH_VERSION in shared MQL5 contract")

    scale_macros = {
        "FractalLeftH1": "GS_HASH_SCALE_FRACTAL_LEFT_H1",
        "FractalRightH1": "GS_HASH_SCALE_FRACTAL_RIGHT_H1",
        "FractalLeftM5": "GS_HASH_SCALE_FRACTAL_LEFT_M5",
        "FractalRightM5": "GS_HASH_SCALE_FRACTAL_RIGHT_M5",
        "MinSwingH1Atr": "GS_HASH_SCALE_MIN_SWING_H1",
        "MinSwingM5Atr": "GS_HASH_SCALE_MIN_SWING_M5",
        "BreakBufferAtr": "GS_HASH_SCALE_BREAK_BUFFER",
        "ScoreThreshold": "GS_HASH_SCALE_SCORE_THRESHOLD",
        "MinRR": "GS_HASH_SCALE_MIN_RR",
        "SLBufferAtr": "GS_HASH_SCALE_SL_BUFFER",
        "NewsSLFactor": "GS_HASH_SCALE_NEWS_SL_FACTOR",
    }
    scales: dict[str, int] = {}
    for key, macro in scale_macros.items():
        match = re.search(rf"^#define {macro}\s+(\d+)$", source, re.MULTILINE)
        if match is None:
            raise RuntimeError(f"missing {macro} in shared MQL5 contract")
        scales[key] = int(match.group(1))

    vector_values = {
        int(index): tuple(value.strip() for value in raw.split(","))
        for index, raw in re.findall(
            r"^#define GS_HASH_VECTOR_(\d+)_VALUES \{([^}]+)\}$",
            source,
            re.MULTILINE,
        )
    }
    vector_hashes = {
        int(index): digest
        for index, digest in re.findall(
            r'^#define GS_HASH_VECTOR_(\d+)_EXPECTED "([0-9a-f]{64})"
            source,
            re.MULTILINE,
        )
    }
    if not vector_values or vector_values.keys() != vector_hashes.keys():
        raise RuntimeError("shared MQL5 hash vectors are incomplete or mismatched")
    if sorted(vector_values) != list(range(1, len(vector_values) + 1)):
        raise RuntimeError("shared MQL5 hash vectors must be consecutively numbered")
    vectors = tuple(
        (vector_values[index], vector_hashes[index])
        for index in sorted(vector_values)
    )
    if any(len(values) != len(scale_macros) for values, _digest in vectors):
        raise RuntimeError("shared MQL5 hash vector must contain exactly 11 values")
    return version_match.group(1), scales, vectors


HASH_VERSION, PARAMETER_SCALES, HASH_TEST_VECTORS = _load_shared_contract()

# (canonical key, MT5 input alias, is_integer)
PARAMETER_FIELDS = (
    ("FractalLeftH1", "InpFractalLeftH1", True),
    ("FractalRightH1", "InpFractalRightH1", True),
    ("FractalLeftM5", "InpFractalLeftM5", True),
    ("FractalRightM5", "InpFractalRightM5", True),
    ("MinSwingH1Atr", "InpMinSwingH1Atr", False),
    ("MinSwingM5Atr", "InpMinSwingM5Atr", False),
    ("BreakBufferAtr", "InpBreakBufferAtr", False),
    ("ScoreThreshold", "InpScoreThreshold", True),
    ("MinRR", "InpMinRR", False),
    ("SLBufferAtr", "InpSLBufferAtr", False),
    ("NewsSLFactor", "InpNewsSLFactor", False),
)
PARAMETERS = tuple(
    (key, alias, PARAMETER_SCALES[key], is_integer)
    for key, alias, is_integer in PARAMETER_FIELDS
)
INT64_MIN = -(1 << 63)
INT64_MAX = (1 << 63) - 1
UINT64_MASK = (1 << 64) - 1
SIGN_BIT = 1 << 63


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
    """Read supported MT5 .set keys; exclude known provenance from the vector."""
    values: dict[str, str] = {}
    aliases = {alias: key for key, alias, _scale, _is_integer in PARAMETERS}
    aliases.update({key: key for key, _alias, _scale, _is_integer in PARAMETERS})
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
            continue
        else:
            raise ValueError(
                f"{Path(path).name}:{line_number}: unknown .set key "
                f"{source_name!r}; expected an optimized parameter or known "
                "provenance input"
            )
    return values


def _ordered_binary64_bits(value: float) -> int:
    """Map IEEE-754 bits to monotonically ordered unsigned integers."""
    bits = struct.unpack(">Q", struct.pack(">d", value))[0]
    if bits & SIGN_BIT:
        return (~bits) & UINT64_MASK
    return bits | SIGN_BIT


def _scaled_integer(raw: str, scale: int, key: str) -> int:
    """Convert a decimal token to its canonical scaled integer, allowing <=1 ULP."""
    try:
        number = Decimal(str(raw))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"invalid decimal for {key}: {raw}") from exc
    if not number.is_finite():
        raise ValueError(f"{key} must be finite")

    binary_value = float(number)
    if not math.isfinite(binary_value):
        raise ValueError(f"{key} is outside finite binary64 range")

    scaled = binary_value * scale
    if not math.isfinite(scaled):
        raise ValueError(f"{key} scaled value is not finite")

    # All currently approved optimized double parameters have non-negative ranges.
    if scaled < 0 or (scaled == 0.0 and math.copysign(1.0, scaled) < 0):
        raise ValueError(f"{key} must be non-negative and not negative zero")

    nearest = math.floor(scaled + 0.5)
    if nearest < INT64_MIN or nearest > INT64_MAX:
        raise ValueError(f"{key} scaled integer exceeds signed 64-bit range")

    nearest_float = float(nearest)
    distance = abs(
        _ordered_binary64_bits(scaled) - _ordered_binary64_bits(nearest_float)
    )
    if distance > 1:
        raise ValueError(
            f"{key} scaled value exceeds 1 ULP from an integer (distance={distance})"
        )
    return nearest


def _canonical_integer(raw: str, scale: int, key: str, is_integer: bool) -> int:
    if is_integer:
        try:
            number = Decimal(str(raw))
        except (InvalidOperation, ValueError) as exc:
            raise ValueError(f"invalid integer for {key}: {raw}") from exc
        if not number.is_finite():
            raise ValueError(f"{key} must be finite")
        if number != number.to_integral_value():
            raise ValueError(f"{key} must be an integer")
        value = int(number)
        if value < INT64_MIN or value > INT64_MAX:
            raise ValueError(f"{key} exceeds signed 64-bit range")
        return value
    return _scaled_integer(raw, scale, key)


def canonical_payload(values: dict[str, str]) -> str:
    """Serialize the exact GS-PARAM-HASH-V2 parameter-only payload."""
    lines = [HASH_VERSION]
    for key, _alias, scale, is_integer in PARAMETERS:
        if key not in values:
            raise ValueError(f"missing optimized parameter: {key}")
        value = _canonical_integer(values[key], scale, key, is_integer)
        lines.append(f"{key}={value}")
    return "\n".join(lines) + "\n"


def calculate_param_hash(values: dict[str, str]) -> str:
    """Calculate SHA-256 over the V2 parameter-only canonical payload."""
    return hashlib.sha256(canonical_payload(values).encode("utf-8")).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("set_file", type=Path)
    args = parser.parse_args()
    print(calculate_param_hash(read_set(args.set_file)))


if __name__ == "__main__":
    main()
,
            source,
            re.MULTILINE,
        )
    }
    if not vector_values or vector_values.keys() != vector_hashes.keys():
        raise RuntimeError("shared MQL5 hash vectors are incomplete or mismatched")
    if sorted(vector_values) != list(range(1, len(vector_values) + 1)):
        raise RuntimeError("shared MQL5 hash vectors must be consecutively numbered")
    vectors = tuple(
        (vector_values[index], vector_hashes[index])
        for index in sorted(vector_values)
    )
    if any(len(values) != len(scale_macros) for values, _digest in vectors):
        raise RuntimeError("shared MQL5 hash vector must contain exactly 11 values")
    return version_match.group(1), scales, vectors


HASH_VERSION, PARAMETER_SCALES, HASH_TEST_VECTORS = _load_shared_contract()

# (canonical key, MT5 input alias, is_integer)
PARAMETER_FIELDS = (
    ("FractalLeftH1", "InpFractalLeftH1", True),
    ("FractalRightH1", "InpFractalRightH1", True),
    ("FractalLeftM5", "InpFractalLeftM5", True),
    ("FractalRightM5", "InpFractalRightM5", True),
    ("MinSwingH1Atr", "InpMinSwingH1Atr", False),
    ("MinSwingM5Atr", "InpMinSwingM5Atr", False),
    ("BreakBufferAtr", "InpBreakBufferAtr", False),
    ("ScoreThreshold", "InpScoreThreshold", True),
    ("MinRR", "InpMinRR", False),
    ("SLBufferAtr", "InpSLBufferAtr", False),
    ("NewsSLFactor", "InpNewsSLFactor", False),
)
PARAMETERS = tuple(
    (key, alias, PARAMETER_SCALES[key], is_integer)
    for key, alias, is_integer in PARAMETER_FIELDS
)
INT64_MIN = -(1 << 63)
INT64_MAX = (1 << 63) - 1
UINT64_MASK = (1 << 64) - 1
SIGN_BIT = 1 << 63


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
    """Read supported MT5 .set keys; exclude known provenance from the vector."""
    values: dict[str, str] = {}
    aliases = {alias: key for key, alias, _scale, _is_integer in PARAMETERS}
    aliases.update({key: key for key, _alias, _scale, _is_integer in PARAMETERS})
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
            continue
        else:
            raise ValueError(
                f"{Path(path).name}:{line_number}: unknown .set key "
                f"{source_name!r}; expected an optimized parameter or known "
                "provenance input"
            )
    return values


def _ordered_binary64_bits(value: float) -> int:
    """Map IEEE-754 bits to monotonically ordered unsigned integers."""
    bits = struct.unpack(">Q", struct.pack(">d", value))[0]
    if bits & SIGN_BIT:
        return (~bits) & UINT64_MASK
    return bits | SIGN_BIT


def _scaled_integer(raw: str, scale: int, key: str) -> int:
    """Convert a decimal token to its canonical scaled integer, allowing <=1 ULP."""
    try:
        number = Decimal(str(raw))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"invalid decimal for {key}: {raw}") from exc
    if not number.is_finite():
        raise ValueError(f"{key} must be finite")

    binary_value = float(number)
    if not math.isfinite(binary_value):
        raise ValueError(f"{key} is outside finite binary64 range")

    scaled = binary_value * scale
    if not math.isfinite(scaled):
        raise ValueError(f"{key} scaled value is not finite")

    # All currently approved optimized double parameters have non-negative ranges.
    if scaled < 0 or (scaled == 0.0 and math.copysign(1.0, scaled) < 0):
        raise ValueError(f"{key} must be non-negative and not negative zero")

    nearest = math.floor(scaled + 0.5)
    if nearest < INT64_MIN or nearest > INT64_MAX:
        raise ValueError(f"{key} scaled integer exceeds signed 64-bit range")

    nearest_float = float(nearest)
    distance = abs(
        _ordered_binary64_bits(scaled) - _ordered_binary64_bits(nearest_float)
    )
    if distance > 1:
        raise ValueError(
            f"{key} scaled value exceeds 1 ULP from an integer (distance={distance})"
        )
    return nearest


def _canonical_integer(raw: str, scale: int, key: str, is_integer: bool) -> int:
    if is_integer:
        try:
            number = Decimal(str(raw))
        except (InvalidOperation, ValueError) as exc:
            raise ValueError(f"invalid integer for {key}: {raw}") from exc
        if not number.is_finite():
            raise ValueError(f"{key} must be finite")
        if number != number.to_integral_value():
            raise ValueError(f"{key} must be an integer")
        value = int(number)
        if value < INT64_MIN or value > INT64_MAX:
            raise ValueError(f"{key} exceeds signed 64-bit range")
        return value
    return _scaled_integer(raw, scale, key)


def canonical_payload(values: dict[str, str]) -> str:
    """Serialize the exact GS-PARAM-HASH-V2 parameter-only payload."""
    lines = [HASH_VERSION]
    for key, _alias, scale, is_integer in PARAMETERS:
        if key not in values:
            raise ValueError(f"missing optimized parameter: {key}")
        value = _canonical_integer(values[key], scale, key, is_integer)
        lines.append(f"{key}={value}")
    return "\n".join(lines) + "\n"


def calculate_param_hash(values: dict[str, str]) -> str:
    """Calculate SHA-256 over the V2 parameter-only canonical payload."""
    return hashlib.sha256(canonical_payload(values).encode("utf-8")).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("set_file", type=Path)
    args = parser.parse_args()
    print(calculate_param_hash(read_set(args.set_file)))


if __name__ == "__main__":
    main()
,
            source,
            re.MULTILINE,
        )
    }
    if not vector_values or vector_values.keys() != vector_hashes.keys():
        raise RuntimeError("shared MQL5 hash vectors are incomplete or mismatched")
    if sorted(vector_values) != list(range(1, len(vector_values) + 1)):
        raise RuntimeError("shared MQL5 hash vectors must be consecutively numbered")
    vectors = tuple(
        (vector_values[index], vector_hashes[index])
        for index in sorted(vector_values)
    )
    if any(len(values) != len(scale_macros) for values, _digest in vectors):
        raise RuntimeError("shared MQL5 hash vector must contain exactly 11 values")
    return version_match.group(1), scales, vectors


HASH_VERSION, PARAMETER_SCALES, HASH_TEST_VECTORS = _load_shared_contract()

# (canonical key, MT5 input alias, is_integer)
PARAMETER_FIELDS = (
    ("FractalLeftH1", "InpFractalLeftH1", True),
    ("FractalRightH1", "InpFractalRightH1", True),
    ("FractalLeftM5", "InpFractalLeftM5", True),
    ("FractalRightM5", "InpFractalRightM5", True),
    ("MinSwingH1Atr", "InpMinSwingH1Atr", False),
    ("MinSwingM5Atr", "InpMinSwingM5Atr", False),
    ("BreakBufferAtr", "InpBreakBufferAtr", False),
    ("ScoreThreshold", "InpScoreThreshold", True),
    ("MinRR", "InpMinRR", False),
    ("SLBufferAtr", "InpSLBufferAtr", False),
    ("NewsSLFactor", "InpNewsSLFactor", False),
)
PARAMETERS = tuple(
    (key, alias, PARAMETER_SCALES[key], is_integer)
    for key, alias, is_integer in PARAMETER_FIELDS
)
INT64_MIN = -(1 << 63)
INT64_MAX = (1 << 63) - 1
UINT64_MASK = (1 << 64) - 1
SIGN_BIT = 1 << 63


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
    """Read supported MT5 .set keys; exclude known provenance from the vector."""
    values: dict[str, str] = {}
    aliases = {alias: key for key, alias, _scale, _is_integer in PARAMETERS}
    aliases.update({key: key for key, _alias, _scale, _is_integer in PARAMETERS})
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
            continue
        else:
            raise ValueError(
                f"{Path(path).name}:{line_number}: unknown .set key "
                f"{source_name!r}; expected an optimized parameter or known "
                "provenance input"
            )
    return values


def _ordered_binary64_bits(value: float) -> int:
    """Map IEEE-754 bits to monotonically ordered unsigned integers."""
    bits = struct.unpack(">Q", struct.pack(">d", value))[0]
    if bits & SIGN_BIT:
        return (~bits) & UINT64_MASK
    return bits | SIGN_BIT


def _scaled_integer(raw: str, scale: int, key: str) -> int:
    """Convert a decimal token to its canonical scaled integer, allowing <=1 ULP."""
    try:
        number = Decimal(str(raw))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"invalid decimal for {key}: {raw}") from exc
    if not number.is_finite():
        raise ValueError(f"{key} must be finite")

    binary_value = float(number)
    if not math.isfinite(binary_value):
        raise ValueError(f"{key} is outside finite binary64 range")

    scaled = binary_value * scale
    if not math.isfinite(scaled):
        raise ValueError(f"{key} scaled value is not finite")

    # All currently approved optimized double parameters have non-negative ranges.
    if scaled < 0 or (scaled == 0.0 and math.copysign(1.0, scaled) < 0):
        raise ValueError(f"{key} must be non-negative and not negative zero")

    nearest = math.floor(scaled + 0.5)
    if nearest < INT64_MIN or nearest > INT64_MAX:
        raise ValueError(f"{key} scaled integer exceeds signed 64-bit range")

    nearest_float = float(nearest)
    distance = abs(
        _ordered_binary64_bits(scaled) - _ordered_binary64_bits(nearest_float)
    )
    if distance > 1:
        raise ValueError(
            f"{key} scaled value exceeds 1 ULP from an integer (distance={distance})"
        )
    return nearest


def _canonical_integer(raw: str, scale: int, key: str, is_integer: bool) -> int:
    if is_integer:
        try:
            number = Decimal(str(raw))
        except (InvalidOperation, ValueError) as exc:
            raise ValueError(f"invalid integer for {key}: {raw}") from exc
        if not number.is_finite():
            raise ValueError(f"{key} must be finite")
        if number != number.to_integral_value():
            raise ValueError(f"{key} must be an integer")
        value = int(number)
        if value < INT64_MIN or value > INT64_MAX:
            raise ValueError(f"{key} exceeds signed 64-bit range")
        return value
    return _scaled_integer(raw, scale, key)


def canonical_payload(values: dict[str, str]) -> str:
    """Serialize the exact GS-PARAM-HASH-V2 parameter-only payload."""
    lines = [HASH_VERSION]
    for key, _alias, scale, is_integer in PARAMETERS:
        if key not in values:
            raise ValueError(f"missing optimized parameter: {key}")
        value = _canonical_integer(values[key], scale, key, is_integer)
        lines.append(f"{key}={value}")
    return "\n".join(lines) + "\n"


def calculate_param_hash(values: dict[str, str]) -> str:
    """Calculate SHA-256 over the V2 parameter-only canonical payload."""
    return hashlib.sha256(canonical_payload(values).encode("utf-8")).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("set_file", type=Path)
    args = parser.parse_args()
    print(calculate_param_hash(read_set(args.set_file)))


if __name__ == "__main__":
    main()
,
            source,
            re.MULTILINE,
        )
    }
    if not vector_values or vector_values.keys() != vector_hashes.keys():
        raise RuntimeError("shared MQL5 hash vectors are incomplete or mismatched")
    if sorted(vector_values) != list(range(1, len(vector_values) + 1)):
        raise RuntimeError("shared MQL5 hash vectors must be consecutively numbered")
    vectors = tuple(
        (vector_values[index], vector_hashes[index])
        for index in sorted(vector_values)
    )
    if any(len(values) != len(scale_macros) for values, _digest in vectors):
        raise RuntimeError("shared MQL5 hash vector must contain exactly 11 values")
    return version_match.group(1), scales, vectors


HASH_VERSION, PARAMETER_SCALES, HASH_TEST_VECTORS = _load_shared_contract()

# (canonical key, MT5 input alias, is_integer)
PARAMETER_FIELDS = (
    ("FractalLeftH1", "InpFractalLeftH1", True),
    ("FractalRightH1", "InpFractalRightH1", True),
    ("FractalLeftM5", "InpFractalLeftM5", True),
    ("FractalRightM5", "InpFractalRightM5", True),
    ("MinSwingH1Atr", "InpMinSwingH1Atr", False),
    ("MinSwingM5Atr", "InpMinSwingM5Atr", False),
    ("BreakBufferAtr", "InpBreakBufferAtr", False),
    ("ScoreThreshold", "InpScoreThreshold", True),
    ("MinRR", "InpMinRR", False),
    ("SLBufferAtr", "InpSLBufferAtr", False),
    ("NewsSLFactor", "InpNewsSLFactor", False),
)
PARAMETERS = tuple(
    (key, alias, PARAMETER_SCALES[key], is_integer)
    for key, alias, is_integer in PARAMETER_FIELDS
)
INT64_MIN = -(1 << 63)
INT64_MAX = (1 << 63) - 1
UINT64_MASK = (1 << 64) - 1
SIGN_BIT = 1 << 63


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
    """Read supported MT5 .set keys; exclude known provenance from the vector."""
    values: dict[str, str] = {}
    aliases = {alias: key for key, alias, _scale, _is_integer in PARAMETERS}
    aliases.update({key: key for key, _alias, _scale, _is_integer in PARAMETERS})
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
            continue
        else:
            raise ValueError(
                f"{Path(path).name}:{line_number}: unknown .set key "
                f"{source_name!r}; expected an optimized parameter or known "
                "provenance input"
            )
    return values


def _ordered_binary64_bits(value: float) -> int:
    """Map IEEE-754 bits to monotonically ordered unsigned integers."""
    bits = struct.unpack(">Q", struct.pack(">d", value))[0]
    if bits & SIGN_BIT:
        return (~bits) & UINT64_MASK
    return bits | SIGN_BIT


def _scaled_integer(raw: str, scale: int, key: str) -> int:
    """Convert a decimal token to its canonical scaled integer, allowing <=1 ULP."""
    try:
        number = Decimal(str(raw))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"invalid decimal for {key}: {raw}") from exc
    if not number.is_finite():
        raise ValueError(f"{key} must be finite")

    binary_value = float(number)
    if not math.isfinite(binary_value):
        raise ValueError(f"{key} is outside finite binary64 range")

    scaled = binary_value * scale
    if not math.isfinite(scaled):
        raise ValueError(f"{key} scaled value is not finite")

    # All currently approved optimized double parameters have non-negative ranges.
    if scaled < 0 or (scaled == 0.0 and math.copysign(1.0, scaled) < 0):
        raise ValueError(f"{key} must be non-negative and not negative zero")

    nearest = math.floor(scaled + 0.5)
    if nearest < INT64_MIN or nearest > INT64_MAX:
        raise ValueError(f"{key} scaled integer exceeds signed 64-bit range")

    nearest_float = float(nearest)
    distance = abs(
        _ordered_binary64_bits(scaled) - _ordered_binary64_bits(nearest_float)
    )
    if distance > 1:
        raise ValueError(
            f"{key} scaled value exceeds 1 ULP from an integer (distance={distance})"
        )
    return nearest


def _canonical_integer(raw: str, scale: int, key: str, is_integer: bool) -> int:
    if is_integer:
        try:
            number = Decimal(str(raw))
        except (InvalidOperation, ValueError) as exc:
            raise ValueError(f"invalid integer for {key}: {raw}") from exc
        if not number.is_finite():
            raise ValueError(f"{key} must be finite")
        if number != number.to_integral_value():
            raise ValueError(f"{key} must be an integer")
        value = int(number)
        if value < INT64_MIN or value > INT64_MAX:
            raise ValueError(f"{key} exceeds signed 64-bit range")
        return value
    return _scaled_integer(raw, scale, key)


def canonical_payload(values: dict[str, str]) -> str:
    """Serialize the exact GS-PARAM-HASH-V2 parameter-only payload."""
    lines = [HASH_VERSION]
    for key, _alias, scale, is_integer in PARAMETERS:
        if key not in values:
            raise ValueError(f"missing optimized parameter: {key}")
        value = _canonical_integer(values[key], scale, key, is_integer)
        lines.append(f"{key}={value}")
    return "\n".join(lines) + "\n"


def calculate_param_hash(values: dict[str, str]) -> str:
    """Calculate SHA-256 over the V2 parameter-only canonical payload."""
    return hashlib.sha256(canonical_payload(values).encode("utf-8")).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("set_file", type=Path)
    args = parser.parse_args()
    print(calculate_param_hash(read_set(args.set_file)))


if __name__ == "__main__":
    main()
