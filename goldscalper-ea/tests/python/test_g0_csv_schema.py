import csv
import re
from pathlib import Path
import pytest

from tools.csv_schema import CONFIG_SNAPSHOT_FIELDS, G0_PARAM_HASH_VERSION, G0_SCHEMA_VERSION, RUN_MANIFEST_FIELDS, validate_g0_csv

ROOT=Path(__file__).parents[2]
WRITER=ROOT/"src/MQL5/Include/GoldScalper/Logging/CsvWriter.mqh"
ENTRY=ROOT/"src/MQL5/Experts/GoldScalper/GoldScalper.mq5"
CONSTANTS=ROOT/"src/MQL5/Include/GoldScalper/Config/Constants.mqh"
DOC=ROOT/"docs/csv-schema.md"


def method(source,name,next_name=None):
    start=re.search(rf"bool\s+{name}\s*\(",source)
    assert start
    if next_name is None: return source[start.start():]
    end=re.search(rf"bool\s+{next_name}\s*\(",source[start.end():])
    assert end
    return source[start.start():start.end()+end.start()]


def helper(source,name,next_name):
    start=re.search(rf"(?:bool|string)\s+{name}\s*\(",source)
    assert start
    end=re.search(rf"(?:bool|string)\s+{next_name}\s*\(",source[start.end():])
    assert end
    return source[start.start():start.end()+end.start()]


def split_cpp(expression):
    out=[];part=[];quoted=False;escaped=False;depth=0
    for ch in expression:
        if quoted:
            part.append(ch)
            if escaped: escaped=False
            elif ch=="\\": escaped=True
            elif ch=='"': quoted=False
        elif ch=='"': quoted=True;part.append(ch)
        elif ch=="(": depth+=1;part.append(ch)
        elif ch==")": depth-=1;part.append(ch)
        elif ch=="+" and depth==0: out.append("".join(part).strip());part=[]
        else: part.append(ch)
    assert not quoted and depth==0
    out.append("".join(part).strip())
    return out


def row_fields(expression):
    fields=[""]
    for token in split_cpp(expression):
        if token.startswith('"') and token.endswith('"'):
            literal=token[1:-1].replace(r'\"','"').replace(r'\\','\\')
            chunks=literal.split(";")
            fields[-1]+=chunks[0]
            fields.extend(chunks[1:])
        else: fields[-1]+=re.sub(r"\s+","",token)
    return fields


def header_row(name,next_name=None):
    section=method(WRITER.read_text(encoding="utf-8"),name,next_name)
    h=re.search(r'string\s+header\s*=\s*"([^"]+)"\s*;',section)
    r=re.search(r"string\s+row\s*=(.*?);\s*return\s+GS_CsvWriteRow",section,re.S)
    assert h and r
    return h.group(1).split(";"),row_fields(r.group(1))


def documented_fields(heading):
    document=DOC.read_text(encoding="utf-8")
    section=re.search(rf"^###\s+{re.escape(heading)}\s*$([\s\S]*?)(?=^###\s|\Z)",document,re.M)
    assert section
    return re.findall(r"^\|\s*\d+\s*\|\s*([a-z][a-z0-9_]*)\s*\|",section.group(1),re.M)


def write_csv(path,header,rows):
    with path.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,delimiter=";",lineterminator="\r\n")
        writer.writerow(header);writer.writerows(rows)


def valid_row(fields):
    row=["sample"]*len(fields)
    row[fields.index("schema_version")]=G0_SCHEMA_VERSION
    row[fields.index("param_hash_version")]=G0_PARAM_HASH_VERSION
    return row


def test_g0_schema_version_1_1_is_documented():
    constants=CONSTANTS.read_text(encoding="utf-8")
    assert re.search(r'^#define\s+GS_CSV_SCHEMA_G0\s+"1\.1"',constants,re.M)
    assert "Versi skema G0 saat ini: 1.1" in DOC.read_text(encoding="utf-8")


def test_config_snapshot_header_row_fields_and_documentation_match():
    header,row=header_row("GS_WriteConfigSnapshot","GS_WriteRunManifest")
    assert header==list(CONFIG_SNAPSHOT_FIELDS) and len(header)==len(row)==32
    assert documented_fields("config_snapshot.csv")==header
    mapping=dict(zip(header,row))
    assert header[-1]=="param_hash_version"
    assert mapping["param_hash"]=="GS_CsvEscapeField(cfg.param_hash)"
    assert mapping["logic_hash"]=="GS_CsvEscapeField(cfg.logic_hash)"
    assert mapping["constants_hash"]=="GS_CsvEscapeField(cfg.constants_hash)"
    assert mapping["param_hash_version"]=="GS_CsvEscapeField(GS_PARAM_HASH_VER)"


def test_run_manifest_header_row_fields_and_documentation_match():
    header,row=header_row("GS_WriteRunManifest")
    assert header==list(RUN_MANIFEST_FIELDS) and len(header)==len(row)==17
    assert documented_fields("run_manifest.csv")==header
    assert header[-1]=="param_hash_version"
    assert row[-1]=="GS_CsvEscapeField(GS_PARAM_HASH_VER)"


def test_six_optimized_double_fields_keep_two_decimal_places():
    header,row=header_row("GS_WriteConfigSnapshot","GS_WriteRunManifest")
    mapping=dict(zip(header,row))
    expected={
      "min_swing_h1_atr":"DoubleToString(cfg.min_swing_h1_atr,2)",
      "min_swing_m5_atr":"DoubleToString(cfg.min_swing_m5_atr,2)",
      "break_buffer_atr":"DoubleToString(cfg.break_buffer_atr,2)",
      "min_rr":"DoubleToString(cfg.min_rr,2)",
      "sl_buffer_atr":"DoubleToString(cfg.sl_buffer_atr,2)",
      "news_sl_factor":"DoubleToString(cfg.news_sl_factor,2)",
    }
    for key,value in expected.items(): assert mapping[key]==value


def test_writer_semicolon_delimiter_and_header_only_when_empty():
    writer=method(WRITER.read_text(encoding="utf-8"),"GS_CsvWriteRow","GS_CsvInit")
    assert re.search(r"FileOpen\(path,[^;]*FILE_CSV[^;]*,';'\)",writer)
    assert "GS_CsvWriteStringChecked(handle,header+" in writer
    assert re.search(r"if\s*\(\s*FileSize\(handle\)\s*==\s*0\s*&&",writer)
    assert "GS_CsvWriteStringChecked(handle,row+" in writer


def test_versioned_filename_and_exact_existing_header_guard():
    source=WRITER.read_text(encoding="utf-8")
    writer=method(source,"GS_CsvWriteRow","GS_CsvInit")
    versioned=helper(source,"GS_CsvVersionedFileName","GS_CsvHeaderMatches")
    guard=helper(source,"GS_CsvHeaderMatches","GS_CsvEscapeField")
    assert "GS_CsvVersionedFileName(file_name)" in writer
    assert "GS_CSV_SCHEMA_G0" in versioned
    assert "FileIsExist(path,FILE_COMMON)" in writer
    assert "GS_CsvHeaderMatches(path,header)" in writer
    assert "FileReadString(handle)" in guard and "actual_header==expected_header" in guard


def test_dynamic_string_fields_use_csv_escaping():
    source=WRITER.read_text(encoding="utf-8")
    escape=helper(source,"GS_CsvEscapeField","GS_CsvWriteRow")
    assert 'StringFind(value,";")' in escape
    assert r'StringFind(value,"\"")' in escape
    assert r'StringFind(value,"\r")' in escape
    assert r'StringFind(value,"\n")' in escape
    assert r'StringReplace(escaped,"\"","\"\"")' in escape
    assert "GS_CsvEscapeField(" in method(source,"GS_WriteConfigSnapshot","GS_WriteRunManifest")
    assert "GS_CsvEscapeField(" in method(source,"GS_WriteRunManifest")


def test_ondeinit_guard_keeps_failed_initialization_from_logging():
    source=ENTRY.read_text(encoding="utf-8")
    body=re.search(r"void\s+OnDeinit\s*\([^)]*\)\s*\{([\s\S]*?)\n  \}",source)
    assert body and re.search(r"if\s*\(\s*!g_initialized\s*\)\s*return\s*;",body.group(1))



def test_writer_checks_folder_seek_and_short_write_failures():
    source=WRITER.read_text(encoding="utf-8")
    ensure=re.search(r"bool\s+GS_CsvEnsureFolder\s*\([^)]*\)\s*\{([\s\S]*?)\n  \}",source)
    checked=re.search(r"bool\s+GS_CsvWriteStringChecked\s*\([^)]*\)\s*\{([\s\S]*?)\n  \}",source)
    writer=method(source,"GS_CsvWriteRow","GS_CsvInit")
    assert ensure and "FolderCreate(folder,FILE_COMMON)" in ensure.group(1)
    assert "probe_error==5018" in ensure.group(1)
    assert checked and "FileWriteString(handle,value)" in checked.group(1)
    assert "written!=expected" in checked.group(1)
    assert "GS_CsvRecordError(" in checked.group(1)
    assert "if(!FileSeek(handle,0,SEEK_END))" in writer
    assert "GS_CsvWriteStringChecked(handle,header+" in writer
    assert "GS_CsvWriteStringChecked(handle,row+" in writer
    assert "FileFlush(handle);" in writer
    assert "if(!FileFlush" not in writer


def test_csv_initialization_and_write_failures_remain_passive():
    source=ENTRY.read_text(encoding="utf-8")
    oninit=re.search(r"int\s+OnInit\s*\(\s*\)\s*\{([\s\S]*?)\n  \}\s*\n\nvoid\s+OnDeinit",source)
    ondeinit=re.search(r"void\s+OnDeinit\s*\([^)]*\)\s*\{([\s\S]*?)\n  \}",source)
    assert oninit and ondeinit
    body=oninit.group(1)
    assert "bool csv_ready=GS_CsvInit(run_id);" in body
    assert "bool snapshot_written=GS_WriteConfigSnapshot(" in body
    assert "g_initialized=true;" in body
    assert "return INIT_FAILED;" not in body[body.index("bool csv_ready="):]
    assert "GS_WriteRunManifest(" in ondeinit.group(1)
    assert "run manifest write failed" in ondeinit.group(1)
    assert re.search(r"if\s*\(\s*!g_initialized\s*\)\s*return\s*;",ondeinit.group(1))


def test_csv_error_counter_is_incremented_for_each_observable_failure():
    source=WRITER.read_text(encoding="utf-8")
    record=re.search(r"void\s+GS_CsvRecordError\s*\([^)]*\)\s*\{([\s\S]*?)\n  \}",source)
    assert record and "g_gs_log_errors++;" in record.group(1)
    assert "PrintFormat(" in record.group(1)
    assert "GS_CsvRecordError(" in method(source,"GS_CsvWriteRow","GS_CsvInit")

@pytest.mark.parametrize("filename,fields",[
 ("config_snapshot_v1_1.csv",CONFIG_SNAPSHOT_FIELDS),
 ("run_manifest_v1_1.csv",RUN_MANIFEST_FIELDS),
])

def test_validator_accepts_delimiter_quote_and_newline_fields(tmp_path,filename,fields):
    path=tmp_path/filename
    row=valid_row(fields)
    special=["broker;east",'dealer "north"',"line one\nline two"]
    columns=([fields.index("broker"),fields.index("server"),fields.index("account_currency")]
      if "broker" in fields else
      [fields.index("history_quality_note"),fields.index("history_source"),fields.index("tester_model")])
    for index,value in zip(columns,special): row[index]=value
    write_csv(path,list(fields),[row])
    assert validate_g0_csv(path)==1
    with path.open("r",encoding="utf-8",newline="") as stream:
        parsed=list(csv.reader(stream,delimiter=";"))
    assert parsed[1][columns[0]]==special[0]
    assert parsed[1][columns[1]]==special[1]
    assert parsed[1][columns[2]]==special[2]


def test_validator_rejects_wrong_row_width(tmp_path):
    path=tmp_path/"config_snapshot_v1_1.csv"
    write_csv(path,list(CONFIG_SNAPSHOT_FIELDS),[valid_row(CONFIG_SNAPSHOT_FIELDS)[:-1]])
    with pytest.raises(ValueError,match="column count"): validate_g0_csv(path)


def test_validator_rejects_legacy_header_under_v1_1_name(tmp_path):
    path=tmp_path/"config_snapshot_v1_1.csv"
    header=list(CONFIG_SNAPSHOT_FIELDS[:-1])
    write_csv(path,header,[["x"]*len(header)])
    with pytest.raises(ValueError,match="header mismatch"): validate_g0_csv(path)


def test_validator_rejects_unsupported_major_schema(tmp_path):
    path=tmp_path/"run_manifest_v1_1.csv"
    row=valid_row(RUN_MANIFEST_FIELDS)
    row[RUN_MANIFEST_FIELDS.index("schema_version")]="2.0"
    write_csv(path,list(RUN_MANIFEST_FIELDS),[row])
    with pytest.raises(ValueError,match="unsupported schema version"): validate_g0_csv(path)


def test_validator_rejects_wrong_param_hash_version(tmp_path):
    path=tmp_path/"run_manifest_v1_1.csv"
    row=valid_row(RUN_MANIFEST_FIELDS)
    row[RUN_MANIFEST_FIELDS.index("param_hash_version")]="1.1"
    write_csv(path,list(RUN_MANIFEST_FIELDS),[row])
    with pytest.raises(ValueError,match="param_hash_version"): validate_g0_csv(path)
