from decimal import Decimal
import math
from pathlib import Path
import pytest
from tools.param_hash import HASH_TEST_VECTORS, INT32_MAX, INT32_MIN, PARAMETERS, _scaled_integer, calculate_param_hash, canonical_payload, read_set

ROOT=Path(__file__).parents[2]
FIXTURES=ROOT/"tests"/"fixtures"/"param_hash"
EXPECTED={f"case_{i:02d}.set":h for i,(_,h) in enumerate(HASH_TEST_VECTORS,start=1)}

@pytest.mark.parametrize(("filename","expected"),EXPECTED.items())
def test_five_golden_set_hashes(filename,expected):
    values=read_set(FIXTURES/filename)
    idx=int(filename.removeprefix("case_").removesuffix(".set"))-1
    shared_values,shared_expected=HASH_TEST_VECTORS[idx]
    assert tuple(Decimal(values[k]) for k,_,_,_ in PARAMETERS)==tuple(Decimal(v) for v in shared_values)
    assert expected==shared_expected and calculate_param_hash(values)==expected

def test_off_grid_value_is_preserved():
    values=read_set(FIXTURES/"case_05.set")
    assert values["MinSwingM5Atr"]=="0.25"
    assert calculate_param_hash(values)==EXPECTED["case_05.set"]

def test_line_order_independent():
    values=read_set(FIXTURES/"case_01.set")
    assert calculate_param_hash(values)==calculate_param_hash(dict(reversed(list(values.items()))))

def test_hash_changes_for_parameter_change():
    values=read_set(FIXTURES/"case_01.set")
    values["MinRR"]="1.0"
    assert calculate_param_hash(values)!=EXPECTED["case_01.set"]

def test_provenance_does_not_change_hash(tmp_path):
    source=(FIXTURES/"case_01.set").read_text(encoding="utf-8")
    a=tmp_path/"a.set"; b=tmp_path/"b.set"
    a.write_text("InpHistorySource=MT5_TERMINAL_CACHE\nInpTesterModel=UNSPECIFIED\n"+source,encoding="utf-8")
    b.write_text("InpHistorySource=EXTERNAL_TICKS\nInpTesterModel=EVERY_TICK\n"+source,encoding="utf-8")
    assert calculate_param_hash(read_set(a))==calculate_param_hash(read_set(b))

def test_v2_payload_is_scaled_integer_only():
    values=read_set(FIXTURES/"case_05.set")
    assert canonical_payload(values)=="GS-PARAM-HASH-V2\nFractalLeftH1=4\nFractalRightH1=3\nFractalLeftM5=2\nFractalRightM5=2\nMinSwingH1Atr=12\nMinSwingM5Atr=25\nBreakBufferAtr=10\nScoreThreshold=50\nMinRR=12\nSLBufferAtr=35\nNewsSLFactor=7\n"

def test_exact_integer_scaled_value_accepts():
    assert _scaled_integer("14",1,"MinSwingM5Atr")==14

def test_exactly_one_ulp_from_integer_accepts():
    one_ulp = repr(math.nextafter(14.0, math.inf))
    assert _scaled_integer(one_ulp,1,"MinSwingM5Atr")==14

def test_more_than_one_ulp_from_integer_rejects():
    one_ulp = math.nextafter(14.0, math.inf)
    two_ulp = repr(math.nextafter(one_ulp, math.inf))
    with pytest.raises(ValueError,match="exceeds 1 ULP"):
        _scaled_integer(two_ulp,1,"MinSwingM5Atr")

def test_negative_zero_rejects():
    with pytest.raises(ValueError,match="negative zero"):
        _scaled_integer("-0.0",100,"MinSwingM5Atr")

@pytest.mark.parametrize("raw",["NaN","Infinity","-Infinity"])
def test_nonfinite_rejects(raw):
    with pytest.raises(ValueError,match="strict ASCII decimal"):
        _scaled_integer(raw,100,"MinSwingM5Atr")

@pytest.mark.parametrize("raw",["4_0","４"," 4","4 ","4.0"])
def test_int_token_is_strict_ascii(raw):
    values=read_set(FIXTURES/"case_01.set"); values["FractalLeftH1"]=raw
    with pytest.raises(ValueError,match="strict ASCII integer"):
        canonical_payload(values)

@pytest.mark.parametrize("raw",["0_9","．9","0.９"," 0.9","0.9 "])
def test_double_token_is_strict_ascii(raw):
    values=read_set(FIXTURES/"case_01.set"); values["MinRR"]=raw
    with pytest.raises(ValueError,match="strict ASCII decimal"):
        canonical_payload(values)

@pytest.mark.parametrize("value",[str(INT32_MIN),str(INT32_MAX)])
def test_int32_boundaries_accept(value):
    values=read_set(FIXTURES/"case_01.set"); values["FractalLeftH1"]=value
    assert f"FractalLeftH1={value}\n" in canonical_payload(values)

@pytest.mark.parametrize("value",[str(INT32_MIN-1),str(INT32_MAX+1),"3000000000"])
def test_int32_overflow_rejects(value):
    values=read_set(FIXTURES/"case_01.set"); values["FractalLeftH1"]=value
    with pytest.raises(ValueError,match="MQL5 signed 32-bit int range"):
        canonical_payload(values)

def test_scaled_int64_overflow_rejects():
    with pytest.raises(ValueError,match="signed 64-bit range"):
        _scaled_integer("9223372036854775808",1,"MinRR")

def test_missing_parameter_rejects():
    values=read_set(FIXTURES/"case_01.set"); values.pop("MinRR")
    with pytest.raises(ValueError,match="missing optimized parameter"):
        calculate_param_hash(values)

def test_utf8_bom_supported(tmp_path):
    p=tmp_path/"a.set"; p.write_bytes(bytes.fromhex("efbbbf")+b"InpFractalLeftH1=4\r\n")
    assert read_set(p)=={"FractalLeftH1":"4"}

def test_utf16_le_bom_supported(tmp_path):
    p=tmp_path/"a.set"; p.write_bytes("InpFractalLeftH1=4\r\n".encode("utf-16"))
    assert read_set(p)=={"FractalLeftH1":"4"}

def test_utf16_be_rejected(tmp_path):
    p=tmp_path/"a.set"; p.write_bytes(bytes.fromhex("feff")+"InpFractalLeftH1=4\r\n".encode("utf-16-be"))
    with pytest.raises(ValueError,match="UTF-16 BE"): read_set(p)

def test_utf16_without_bom_rejected(tmp_path):
    p=tmp_path/"a.set"; p.write_bytes("InpFractalLeftH1=4\r\n".encode("utf-16-le"))
    with pytest.raises(ValueError,match="UTF-16 requires"): read_set(p)

def test_invalid_utf8_rejected(tmp_path):
    p=tmp_path/"a.set"; p.write_bytes(bytes([0xff]))
    with pytest.raises(ValueError,match="invalid or unsupported"): read_set(p)

@pytest.mark.parametrize(("text","first","second"),[
    ("InpFractalLeftH1=4\nInpFractalLeftH1=5\n","InpFractalLeftH1","InpFractalLeftH1"),
    ("InpFractalLeftH1=4\nFractalLeftH1=4\n","InpFractalLeftH1","FractalLeftH1")
])
def test_duplicate_keys_rejected(tmp_path,text,first,second):
    p=tmp_path/"duplicate.set"; p.write_text(text,encoding="utf-8")
    with pytest.raises(ValueError,match="duplicate optimized parameter") as exc:
        read_set(p)
    msg=str(exc.value)
    assert "duplicate.set:2" in msg and "FractalLeftH1" in msg
    assert f"{first} at line 1" in msg and f"{second} at line 2" in msg

@pytest.mark.parametrize("key",["InpUnknownSwitch","UnexpectedSetting"])
def test_unknown_keys_rejected(tmp_path,key):
    p=tmp_path/"unknown.set"; p.write_text(f"InpFractalLeftH1=4\n{key}=1\n",encoding="utf-8")
    with pytest.raises(ValueError,match="unknown .set key") as exc:
        read_set(p)
    assert "unknown.set:2" in str(exc.value) and key in str(exc.value)

def test_known_provenance_is_not_in_vector(tmp_path):
    p=tmp_path/"prov.set"
    p.write_text("InpHistorySource=MT5_TERMINAL_CACHE\nInpTesterModel=UNSPECIFIED\nInpFractalLeftH1=4\n",encoding="utf-8")
    assert read_set(p)=={"FractalLeftH1":"4"}
