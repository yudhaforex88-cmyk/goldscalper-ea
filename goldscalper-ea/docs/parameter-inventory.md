# GoldScalper EA — Inventaris Parameter v0.1

**Status:** **LOCKED — baseline inventaris v0.1** untuk referensi dan audit pada branch `build/b0-foundation`. Penguncian ini membekukan snapshot inventaris, bukan persetujuan nilai strategi, bukan kontrak hash final, dan bukan otorisasi perubahan kode.  
**Tanggal:** 2026-12-20  
**Baseline source:** PR #3, HEAD sebelum dokumen inventaris ini dibuat: `37755f28a6e98b69f4b6f2c148c5e23b5b338deab912b9b959c3ea38e8eb897a`  
**Normative source:** ADR-002; keputusan yang masih OPEN tetap tidak boleh diberi default implementasi.

## Status penguncian

Pada 2026-12-20, pemilik menyetujui inventaris ini dikunci sebagai baseline v0.1. Konsekuensinya:

- Daftar, tipe sumber, default source, rentang/step yang tercatat, dan klasifikasi pada dokumen ini menjadi snapshot referensi untuk audit berikutnya.
- Ketidaksesuaian yang dicatat tidak dianggap terselesaikan hanya karena dokumen dikunci.
- `InpMinSwingM5Atr` dengan fixture 0.25 versus step 0.1 tetap **OPEN**; belum diputuskan apakah step berlaku sebagai grid optimizer saja atau validasi wajib untuk file `.set`.
- Skala scaled-integer per parameter, presisi desimal yang diterima, toleransi MQL5/Python, dan aturan reject tetap **OPEN**.
- Penguncian ini tidak mengubah ADR-002, tidak mengesahkan default/range/step sebagai keputusan strategi, dan tidak mengizinkan perubahan MQL5/Python atau migrasi hash.

Perubahan berikutnya harus dibuat sebagai versi/revisi baru dengan alasan dan jejak keputusan; jangan mengedit baseline ini secara diam-diam.

## 1. Tujuan dan aturan inventaris

Inventaris ini menjadi dasar penetapan skala scaled-integer G-22. Inventaris membedakan:

1. **Optimizable inputs** — vektor parameter yang masuk `param_hash`.
2. **Strategy constants** — nilai perilaku yang masuk `constants_hash`, setelah status normatifnya diverifikasi.
3. **Run provenance inputs** — metadata identifikasi sumber/model data; bukan parameter strategi dan bukan bagian `param_hash`.
4. **Undecided specification parameters** — keputusan konfigurasi yang disebut ADR/register tetapi belum memiliki tipe/nilai/kontrak implementasi final.
5. **Research/evaluation controls** — pengaturan eksperimen/dataset; bukan parameter trading dan tidak boleh dicampur ke `param_hash`.

Aturan:
- Nilai source code tidak otomatis menjadi keputusan strategi yang disetujui.
- Default di bawah adalah **default source saat inventaris**, bukan rekomendasi atau nilai final.
- Rentang dan step diambil dari `docs/parameters.md`; jika berbeda dengan fixture atau source, perbedaan dicatat, tidak diperbaiki diam-diam.
- `param_hash` hanya berisi 11 optimized inputs yang tercantum di §2, dalam urutan kanonik yang disetujui G-22. Metadata provenance dan konstanta tidak boleh ditambahkan kembali ke `param_hash`.
- Skala integer final, toleransi representasi MQL5 double, aturan validasi step-grid, dan perilaku reject tetap **OPEN** sampai inventaris ditinjau.
- Kolom "presisi kandidat" hanya menunjukkan presisi minimum yang perlu diuji dari range/step/fixture saat ini. Ini bukan keputusan skala.

## 2. Optimizable inputs — source saat ini

Sumber: `src/MQL5/Include/GoldScalper/Config/Inputs.mqh`, `docs/parameters.md`, `tools/param_hash.py`, dan lima fixture `.set`.

| No. | Canonical key | MQL5 input | Tipe MQL5 | Default source | Rentang tercatat | Step tercatat | Presisi kandidat | Status / catatan |
|---:|---|---|---|---:|---:|---:|---:|---|
| 1 | `FractalLeftH1` | `InpFractalLeftH1` | `int` | 5 | 4–7 | 1 | integer | T1a; termasuk `param_hash` |
| 2 | `FractalRightH1` | `InpFractalRightH1` | `int` | 2 | 2–3 | 1 | integer | T1a; termasuk `param_hash` |
| 3 | `FractalLeftM5` | `InpFractalLeftM5` | `int` | 2 | 2–3 | 1 | integer | T1a; termasuk `param_hash` |
| 4 | `FractalRightM5` | `InpFractalRightM5` | `int` | 1 | 1–2 | 1 | integer | T1a; termasuk `param_hash` |
| 5 | `MinSwingH1Atr` | `InpMinSwingH1Atr` | `double` | 0.80 | 0.7–1.5 | 0.1 | 1 desimal minimum | T1b; termasuk `param_hash` |
| 6 | `MinSwingM5Atr` | `InpMinSwingM5Atr` | `double` | 0.30 | 0.2–0.5 | 0.1 | 2 desimal perlu diuji | T1b; fixture case_05 memakai 0.25 yang tidak berada pada grid step 0.1 |
| 7 | `BreakBufferAtr` | `InpBreakBufferAtr` | `double` | 0.15 | 0.10–0.20 | 0.05 | 2 desimal minimum | T1b; termasuk `param_hash` |
| 8 | `ScoreThreshold` | `InpScoreThreshold` | `int` | 40 | 35–55 | 5 | integer | T2; termasuk `param_hash` |
| 9 | `MinRR` | `InpMinRR` | `double` | 0.90 | 0.8–1.5 | 0.1 | 1 desimal minimum | T2; termasuk `param_hash`; owner/stage tetap G-29 OPEN |
| 10 | `SLBufferAtr` | `InpSLBufferAtr` | `double` | 0.20 | 0.15–0.50 | 0.05 | 2 desimal minimum | T3; termasuk `param_hash` |
| 11 | `NewsSLFactor` | `InpNewsSLFactor` | `double` | 0.50 | 0.4–0.8 | 0.1 | 1 desimal minimum | T3; termasuk `param_hash` |

**Jumlah:** 11 optimized inputs = 4 integer + 7 double.

### 2.1 Perbedaan yang perlu diselesaikan

- `MinSwingM5Atr`: dokumentasi menetapkan step 0.1, tetapi fixture `case_05.set` berisi 0.25. Nilai 0.25 berada dalam rentang 0.2–0.5, tetapi bukan kelipatan grid 0.1 dari batas 0.2. Pemilik harus memutuskan apakah step adalah batas optimizer saja atau validasi wajib untuk semua file `.set`.
- Implementasi Python `param_hash.py` saat ini memformat seluruh parameter `double` menjadi 2 desimal. Itu adalah perilaku kode lama, bukan keputusan presisi G-22.
- Parameter double harus diuji pada batas rentang, nilai di antara grid, nilai dengan digit berlebih, representasi desimal ekuivalen, dan nilai yang tidak dapat direpresentasikan sesuai kebijakan MQL5/Python yang kelak disetujui.
- Parameter integer harus menolak pecahan; tidak boleh dikonversi dengan truncation atau rounding.

## 3. Run provenance inputs — bukan parameter strategi

Sumber: `Inputs.mqh`, `GoldScalper.mq5`, dan `dataset-manifest-spec.md`.

| MQL5 input | Tipe | Default source | Tujuan | Hash scope | Validasi |
|---|---|---|---|---|---|
| `InpHistorySource` | `string` | `MT5_TERMINAL_CACHE` | Menyatakan asal data historis | Run provenance / `run_fingerprint` atau `compatibility_key` sesuai manifest; bukan `param_hash` | Harus mengidentifikasi sumber yang nyata; jangan inferensikan kualitas/cakupan dari nama |
| `InpTesterModel` | `string` | `UNSPECIFIED` | Menyatakan model Strategy Tester; saat live, EA menulis `LIVE` | Run provenance / compatibility | `UNSPECIFIED` tidak memenuhi syarat seleksi kandidat final |

**Jumlah:** 2 string metadata. Keduanya tidak boleh ikut optimasi strategi atau vektor `param_hash`.

## 4. Strategy constants yang ditemukan di source

Sumber: `src/MQL5/Include/GoldScalper/Config/Constants.mqh`. Tipe diturunkan dari literal macro. Nilai di bawah adalah nilai source saat inventaris, bukan bukti bahwa keputusan terkait telah APPROVED.

| Macro | Tipe kandidat | Nilai source | Peran | Status normatif / keputusan terkait |
|---|---|---:|---|---|
| `GS_RISK_OP1_PCT` | `double` | 0.5 | Risiko target OP1 (%) | Nilai tercatat ADR-002; pastikan status approval dan formula G-30 |
| `GS_RISK_OP2_PCT` | `double` | 1.0 | Risiko target OP2 (%) | Nilai tercatat ADR-002; pastikan status approval dan formula G-30 |
| `GS_RISK_OP3_PCT` | `double` | 1.5 | Risiko target OP3 (%) | Nilai tercatat ADR-002; pastikan status approval dan formula G-30 |
| `GS_RISK_BASKET_MAX` | `double` | 3.0 | Batas risiko basket (%) | Nilai tercatat ADR-002; hubungan dengan tier DD/G-13 perlu tetap konsisten |
| `GS_DAILY_LOCK_PCT` | `double` | 5.0 | Ambang DAILY_LOCK (%) | Cashflow/day-start semantics G-09 OPEN |
| `GS_LOG_FLOOR` | `int` | 25 | Batas pencatatan skor | G-28 OPEN: nilai dan operator > / >= belum disetujui |
| `GS_CONFIRM_WINDOW_M5` | `int` | 12 | Panjang jendela konfirmasi M5 | G-14 OPEN: bar pertama dan event pembuka belum ditetapkan |
| `GS_ZONE_LOCK_H1` | `int` | 12 | Lock zona INVALID dalam bar H1 | G-11 OPEN: titik awal dan batas expiry belum ditetapkan |
| `GS_REENTRY_WAIT_M5` | `int` | 6 | Jeda re-entry dalam bar M5 | Perlu cocokkan dengan definisi lifecycle basket/cooldown G-19 |
| `GS_MAX_ZONE_DAY` | `int` | 2 | Maksimum basket per zona per hari | Nilai tercatat ADR-002; retensi identitas/counter zona G-10 OPEN |
| `GS_MAX_DAY` | `int` | 4 | Maksimum basket per hari | Nilai tercatat ADR-002; reset/day-boundary G-02 OPEN |
| `GS_OP_MIN_ATR_M5` | `double` | 0.15 | Jarak minimum antar-OP dalam ATR M5 | Nilai tercatat ADR-002; formula/measurement detail G-30 |
| `GS_OP_MIN_SL_D` | `double` | 0.15 | Jarak minimum OP terhadap SL sebagai fraksi D | Nilai tercatat ADR-002; definisi D/placement perlu konsisten dengan A03/G-19 |

**Jumlah:** 13 numeric strategy macros = 6 integer + 7 double.

### 4.1 Manifest/version macros — string, bukan strategy parameter

| Macro | Tipe | Nilai source | Fungsi | Hash treatment |
|---|---|---|---|---|
| `GS_EA_VERSION` | string | `0.1.0-b0` | Versi EA | `run_fingerprint` / provenance |
| `GS_FRACTAL_VERSION` | string | `PF-0.1.0` | Versi indikator/fractal | `run_fingerprint`; juga compatibility bila metrik memerlukannya |
| `GS_CSV_SCHEMA_G0` | string | `1.0` | Versi skema G0 | `run_fingerprint` / schema provenance |
| `GS_PARAM_HASH_VER` | string | `GS-PARAM-HASH-V1` | Versi serializer/hash parameter | Domain/version separator hash |
| `GS_CONSTANTS_CANONICAL` | string | Manifest konstanta hard-coded | Payload untuk `constants_hash` | Harus sinkron dengan daftar konstanta yang diklasifikasikan |
| `GS_LOGIC_CANONICAL` | string | Manifest logika hard-coded | Payload `logic_hash` saat ini | Belum menggantikan manifest file-level yang diwajibkan A05 |

Catatan: `GS_CONSTANTS_CANONICAL` saat ini memuat 13 nilai numerik yang bersesuaian dengan macro di §4, tetapi memakai nama field/serialisasi ringkas tersendiri. Sebelum `constants_hash` dianggap lengkap, perlu ada pemetaan satu-ke-satu yang diuji otomatis dari setiap macro behavior-affecting ke field manifest, klasifikasi semua macro `GS_*`, dan tautan ke keputusan ADR yang disetujui. Jangan mengubah string atau macro secara terpisah.

## 5. Parameter strategi yang sudah disebut tetapi belum terinventaris sebagai input kode final

Tabel ini mencegah parameter yang belum dikodekan hilang dari inventaris. Kolom tipe adalah **tipe implementasi kandidat**, bukan persetujuan tipe/nilai.

| Kelompok / keputusan | Tipe MQL5 kandidat | Satuan / domain | Status | Rujukan |
|---|---|---|---|---|
| ATR timeframe untuk setiap pemakaian H1/M5 | `ENUM_TIMEFRAMES` | timeframe | OPEN | G-01 |
| ATR period untuk setiap pemakaian | `int` | jumlah bar | OPEN | G-01 |
| Day rollover timezone | `string` atau enum zona waktu | zona waktu | OPEN | G-02 |
| Day rollover boundary | `int` / `datetime` policy | menit/hari atau timestamp policy | OPEN | G-02 |
| Zone thickness / geometry | `double` | harga atau xATR H1 | OPEN | G-03 |
| Pivot edge / pivot-bar touch convention | `enum` + `bool` | definisi geometri/event | OPEN | G-03, G-17 |
| TP1/TP2/TP3 target | `double` | R, harga, atau fraksi zona (belum diputuskan) | OPEN | G-04 |
| BE trigger dan R denominator | `double` + enum policy | R/struktur/harga | OPEN | G-04 |
| Basket aggregation / TP priority | enum/policy | state/priority | OPEN | G-04, G-19, G-30 |
| M30 score components and weights | `double` per bobot + enum/profile | skor/bobot | OPEN | G-05 |
| Session schedule | `int`/time-of-day structure | menit, timezone broker | OPEN | G-06 |
| Broker timezone/DST | `int` offset policy atau `string` zone ID | timezone/DST | OPEN | G-02, G-06 |
| Spread threshold | `double` | points atau price; unit belum disetujui | OPEN | G-06, G-20 |
| Margin threshold | `double` | persen/level; unit belum disetujui | OPEN | G-06, G-20 |
| request_hash canonical fields | manifest/string field set | canonical payload | OPEN | G-07 |
| OP1 deviation/slippage policy | `int` atau `double` | points/price | OPEN | G-07 |
| `tolerance_used` meaning/unit/lifecycle | type TBD | TBD | OPEN | G-08 |
| Equity peak and day-start cashflow handling | enum/policy + `double` state | deposit/withdrawal/credit treatment | OPEN | G-09 |
| Zone counter retention across ranking exit/re-entry | enum/policy | identity/lifecycle | OPEN | G-10 |
| INVALID lock start/end semantics | enum/policy | bar index/boundary | OPEN | G-11 |
| Confirmation-window first bar/open event | enum/policy | M5 bar index/event | OPEN | G-14 |
| T5 retry, frozen/recalculated TradePlan, gap behavior | enum/policy | event lifecycle | OPEN | G-15 |
| Zone orientation, breakout/invalidating side, ranking distance | enum + `double` metric | direction/price distance | OPEN | G-16 |
| M5 pattern thresholds (pin bar/engulfing/structure break) | `double` + `int` | ratio, points, bars | OPEN | G-18 |
| Basket terminal state, pending cancellation, cooldown event | enum/policy + `int` | state/bars | OPEN | G-19 |
| SPREAD_WIDE/MARGIN_LOW retry and partial fill/close | enum/policy + `int` | retry count/volume | OPEN | G-20 |
| Friday close source, 60-minute flatten offset, pending cancel | time source + `int` | GMT/broker time/minutes | OPEN | G-21 |
| Counterfactual horizon and price/entry/exit convention | enum + `int` | bars/time/price side | OPEN | G-23 |
| Research-risk mode existence/behavior | enum/bool/policy | mode | OPEN; no mode assumed | G-24 |
| Statistical acceptance thresholds | `double`/int + method enum | PF, DD, stability, stress | OPEN | G-25 |
| Embargo, split boundaries, state reset/warm-up | timestamps + `int`/policy | time/bars | OPEN | G-26 |
| MT5 optimizer pass accounting | `bool`/enum + integer counters | pass status/count | OPEN | G-27 |
| log_floor value and boundary operator | `int` + enum operator | score | OPEN | G-28 |
| MinRR decision owner/stage | architecture enum/policy | signal eligibility | OPEN | G-29 |
| Shared TradePlan/ExitManager formula/state ownership | architecture enum/policy | formula/state lifecycle | OPEN | G-30 |

G-23, G-25, G-26, and G-27 are primarily research/evaluation protocol controls, not optimized trading parameters. They belong in the relevant dataset/split/trial manifests and `run_fingerprint`/provenance only where they affect the identity of a run or evaluation cohort. They must not be inserted into the 11-field `param_hash` vector.

## 6. Data/account/runtime facts — captured, not user-optimized

These values should be captured from the terminal, broker, symbol specification, or tester where available. They are not ordinary EA optimization inputs.

| Fact | Runtime type candidate | Source | Identity use |
|---|---|---|---|
| Symbol name | string | `_Symbol` | `compatibility_key` |
| Chart/test timeframe | `ENUM_TIMEFRAMES` | `_Period` | `compatibility_key` |
| Digits, point, tick size/value, contract size | numeric symbol properties | MT5 symbol specification | symbol-spec fingerprint |
| Volume min/max/step | double | MT5 symbol specification | `compatibility_key` |
| Account currency/type, leverage, initial deposit | string/enum/double | MT5 account properties/tester | `compatibility_key` |
| Commission, swap, spread mode and slippage assumptions | numeric + mode | tester/broker configuration | `compatibility_key` |
| Actual first/last tick and data gaps | datetime + quality status | history/tester data | `run_key` / dataset manifest |
| Tester optimization/forward/visual flags | bool | MT5 tester | `compatibility_key` |
| News file identity/source/version/SHA-256 | string/hash | selected news data file | `compatibility_key` |

## 7. Hash membership contract from this inventory

| Identity | Members |
|---|---|
| `param_hash` | Exactly the 11 optimized inputs in §2, in canonical order |
| `constants_hash` | Complete classified set of behavior-affecting constants from §4 and later approved constants; no unclassified behavior constant |
| `logic_hash` | Versioned manifest of strategy logic source/contracts and relevant build inputs |
| `run_fingerprint` | Composite of the approved hashes, EA/build/version, fractal version, schema versions, and selected runtime provenance |
| `compatibility_key` | Symbol spec, tester/data/cost/account/news/risk/fractal/schema dimensions defined by ADR-002 §8.4 |
| `run_key` | Run fingerprint + compatibility identity + exact data interval + test mode |

Provisional `constants_hash` remains provenance/debugging only and is ineligible for optimization selection, comparative pooling, or final candidate claims.

## 8. Work required before numeric scales are approved

1. Owner reviews the 11 optimized-input rows: names, MQL5 types, defaults, ranges, steps, and whether the optimizer grid is also a strict `.set` validation rule.
2. Resolve the `MinSwingM5Atr=0.25` fixture versus 0.1 step discrepancy.
3. Decide accepted decimal precision per `double` parameter; test boundary and off-grid values. Do not infer precision solely from the existing two-decimal formatter.
4. Define integer scaling exactly (scale factor, signedness, overflow bounds, and conversion/rejection rule) for each optimized parameter.
5. Define exact MQL5 double-to-scaled-integer comparison semantics and Python decimal parsing semantics. No epsilon/tolerance is to be invented.
6. Inventory all behavior-affecting constants and reconcile `GS_CONSTANTS_CANONICAL` with actual macros and approved ADR decisions.
7. Keep OPEN decision parameters out of the final complete constants manifest until their owner-approved values and types are incorporated into ADR-002.
8. Add hash test vectors for valid grid values, valid off-grid values if allowed, excess precision, fractional integer inputs, lower/upper bounds, missing fields, and values that would collide under a proposed scale.
9. Only after the inventory is approved, write the parameter-scale table and a separate coding plan. No MQL5/Python implementation change is authorized by this inventory.

## 9. Source references

- `docs/adr-002-alur-logika.md` — normative strategy flow and current strategy rules.
- `docs/parameters.md` — current parameter ranges/steps summary.
- `docs/decisions/strategy-decision-register.md` — G-01..G-30 decision status; G-22 approved, numeric scales/tolerance still OPEN.
- `docs/amendments/ADR-002-A05-hash-identity.md` — approved G-22 identity hierarchy and precision principle.
- `src/MQL5/Include/GoldScalper/Config/Inputs.mqh` — actual EA inputs.
- `src/MQL5/Include/GoldScalper/Config/Constants.mqh` — current source constants and canonical strings.
- `tools/param_hash.py` — current Python canonicalization implementation; existing formatter is not the approved future scale table.
- `tests/fixtures/param_hash/case_01.set` through `case_05.set` — current hash fixtures.
- `docs/evaluation/dataset-manifest-spec.md` — dataset/run provenance and compatibility dimensions.
