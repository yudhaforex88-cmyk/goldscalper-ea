"""Canonical GoldScalper parameter fingerprint (GS-PARAM-HASH-V2)."""
from __future__ import annotations
import argparse, hashlib, math, re, struct
from decimal import Decimal, InvalidOperation
from pathlib import Path

NON_OPTIMIZED_PROVENANCE_INPUTS = frozenset({"InpHistorySource", "InpTesterModel"})
ASCII_INTEGER = re.compile(r"[+-]?[0-9]+", re.ASCII)
ASCII_DECIMAL = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", re.ASCII)
CONTRACT_PATH = Path(__file__).resolve().parents[1] / "src" / "MQL5" / "Include" / "GoldScalper" / "Config" / "ParamHashContract.mqh"

def _load_shared_contract():
    source = CONTRACT_PATH.read_text(encoding="utf-8")
    version = re.search(r'^#define GS_PARAM_HASH_VERSION "([^"]+)"$', source, re.MULTILINE)
    if version is None:
        raise RuntimeError("missing GS_PARAM_HASH_VERSION in shared MQL5 contract")
    macros = {
        "FractalLeftH1":"GS_HASH_SCALE_FRACTAL_LEFT_H1",
        "FractalRightH1":"GS_HASH_SCALE_FRACTAL_RIGHT_H1",
        "FractalLeftM5":"GS_HASH_SCALE_FRACTAL_LEFT_M5",
        "FractalRightM5":"GS_HASH_SCALE_FRACTAL_RIGHT_M5",
        "MinSwingH1Atr":"GS_HASH_SCALE_MIN_SWING_H1",
        "MinSwingM5Atr":"GS_HASH_SCALE_MIN_SWING_M5",
        "BreakBufferAtr":"GS_HASH_SCALE_BREAK_BUFFER",
        "ScoreThreshold":"GS_HASH_SCALE_SCORE_THRESHOLD",
        "MinRR":"GS_HASH_SCALE_MIN_RR",
        "SLBufferAtr":"GS_HASH_SCALE_SL_BUFFER",
        "NewsSLFactor":"GS_HASH_SCALE_NEWS_SL_FACTOR",
    }
    scales = {}
    for key, macro in macros.items():
        match = re.search(rf"^#define {macro}\s+(\d+)$", source, re.MULTILINE)
        if match is None:
            raise RuntimeError(f"missing {macro} in shared MQL5 contract")
        scales[key] = int(match.group(1))
    vals = {int(i): tuple(v.strip() for v in raw.split(",")) for i, raw in re.findall(r"^#define GS_HASH_VECTOR_(\d+)_VALUES \{([^}]+)\}$", source, re.MULTILINE)}
    hashes = {int(i): h for i, h in re.findall(r'^#define GS_HASH_VECTOR_(\d+)_EXPECTED "([0-9a-f]{64})"$', source, re.MULTILINE)}
    if not vals or vals.keys() != hashes.keys():
        raise RuntimeError("shared MQL5 hash vectors are incomplete or mismatched")
    if sorted(vals) != list(range(1, len(vals)+1)):
        raise RuntimeError("shared MQL5 hash vectors must be consecutively numbered")
    vectors = tuple((vals[i], hashes[i]) for i in sorted(vals))
    if any(len(v) != len(macros) for v, _ in vectors):
        raise RuntimeError("shared MQL5 hash vector must contain exactly 11 values")
    return version.group(1), scales, vectors

HASH_VERSION, PARAMETER_SCALES, HASH_TEST_VECTORS = _load_shared_contract()
DEFAULT_EA_VERSION, DEFAULT_FRACTAL_VERSION = "1.1.0", "PF-0.1.0"
PARAMETER_FIELDS = (
    ("FractalLeftH1","InpFractalLeftH1",True),("FractalRightH1","InpFractalRightH1",True),
    ("FractalLeftM5","InpFractalLeftM5",True),("FractalRightM5","InpFractalRightM5",True),
    ("MinSwingH1Atr","InpMinSwingH1Atr",False),("MinSwingM5Atr","InpMinSwingM5Atr",False),
    ("BreakBufferAtr","InpBreakBufferAtr",False),("ScoreThreshold","InpScoreThreshold",True),
    ("MinRR","InpMinRR",False),("SLBufferAtr","InpSLBufferAtr",False),("NewsSLFactor","InpNewsSLFactor",False),
)
PARAMETERS = tuple((k,a,PARAMETER_SCALES[k],i) for k,a,i in PARAMETER_FIELDS)
INT32_MIN, INT32_MAX = -(1<<31), (1<<31)-1
INT64_MAX, UINT64_MASK, SIGN_BIT = (1<<63)-1, (1<<64)-1, 1<<63

def _decode_set_text(raw: bytes) -> str:
    if raw.startswith(b"\xff\xfe"):
        try: return raw.decode("utf-16")
        except UnicodeDecodeError as exc: raise ValueError("invalid UTF-16 LE .set file") from exc
    if raw.startswith(b"\xfe\xff"):
        raise ValueError("unsupported .set encoding: UTF-16 BE")
    if b"\x00" in raw:
        raise ValueError("unsupported .set encoding: UTF-16 requires a UTF-16 LE BOM")
    try: return raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc: raise ValueError("invalid or unsupported .set encoding") from exc

def read_set(path: str | Path) -> dict[str,str]:
    values = {}
    aliases = {a:k for k,a,_,_ in PARAMETERS}
    aliases.update({k:k for k,_,_,_ in PARAMETERS})
    seen = {}
    for line_number, raw_line in enumerate(_decode_set_text(Path(path).read_bytes()).splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith((";","#")) or "=" not in line: continue
        name, raw_value = line.split("=",1)
        source_name = name.strip()
        key = aliases.get(source_name)
        if key:
            if key in seen:
                first_name, first_line = seen[key]
                raise ValueError(f"{Path(path).name}:{line_number}: duplicate optimized parameter {key}; first occurrence: {first_name} at line {first_line}; duplicate occurrence: {source_name} at line {line_number}")
            seen[key] = (source_name,line_number)
            values[key] = raw_value.split("||",1)[0].strip()
        elif source_name not in NON_OPTIMIZED_PROVENANCE_INPUTS:
            raise ValueError(f"{Path(path).name}:{line_number}: unknown .set key {source_name!r}; expected optimized parameter or known provenance input")
    return values

def _ordered_binary64_bits(value: float) -> int:
    bits = struct.unpack(">Q",struct.pack(">d",value))[0]
    return (~bits)&UINT64_MASK if bits&SIGN_BIT else bits|SIGN_BIT

def _decimal_token(raw: str, key: str, integer: bool) -> Decimal:
    pattern = ASCII_INTEGER if integer else ASCII_DECIMAL
    if not pattern.fullmatch(raw):
        kind = "integer" if integer else "decimal"
        raise ValueError(f"{key} must use a strict ASCII {kind} token")
    try: number = Decimal(raw)
    except (InvalidOperation,ValueError) as exc: raise ValueError(f"invalid numeric token for {key}: {raw}") from exc
    if not number.is_finite(): raise ValueError(f"{key} must be finite")
    return number

def _scaled_integer(raw: str, scale: int, key: str) -> int:
    number = _decimal_token(raw,key,False)
    binary_value = float(number)
    if not math.isfinite(binary_value): raise ValueError(f"{key} is outside finite binary64 range")
    scaled = binary_value*scale
    if not math.isfinite(scaled): raise ValueError(f"{key} scaled value is not finite")
    if scaled<0 or (scaled==0.0 and math.copysign(1.0,scaled)<0):
        raise ValueError(f"{key} must be non-negative and not negative zero")
    nearest = math.floor(scaled+0.5)
    if nearest<0 or nearest>INT64_MAX: raise ValueError(f"{key} scaled integer exceeds signed 64-bit range")
    distance = abs(_ordered_binary64_bits(scaled)-_ordered_binary64_bits(float(nearest)))
    if distance>1: raise ValueError(f"{key} scaled value exceeds 1 ULP from an integer (distance={distance})")
    return nearest

def _canonical_integer(raw: str, scale: int, key: str, is_integer: bool) -> int:
    if is_integer:
        value = int(_decimal_token(raw,key,True))
        if value<INT32_MIN or value>INT32_MAX:
            raise ValueError(f"{key} exceeds MQL5 signed 32-bit int range")
        return value
    return _scaled_integer(raw,scale,key)

def canonical_payload(values: dict[str,str]) -> str:
    lines = [HASH_VERSION]
    for key,_,scale,is_integer in PARAMETERS:
        if key not in values: raise ValueError(f"missing optimized parameter: {key}")
        lines.append(f"{key}={_canonical_integer(values[key],scale,key,is_integer)}")
    return "\n".join(lines)+"\n"

def calculate_param_hash(values: dict[str,str]) -> str:
    return hashlib.sha256(canonical_payload(values).encode("utf-8")).hexdigest()

def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("set_file",type=Path)
    args=parser.parse_args()
    print(calculate_param_hash(read_set(args.set_file)))

if __name__ == "__main__": main()
