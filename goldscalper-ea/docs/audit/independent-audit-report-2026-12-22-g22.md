# Laporan Audit Independen — GoldScalper EA / G-22 Scaled Parameter Hash

**Repository:** `yudhaforex88-cmyk/goldscalper-ea`  
**Branch yang diaudit:** `build/g22-scaled-param-hash`  
**Source baseline yang diuji dan diikat ke evidence MT5:** `925f910f09dc2ee178418d7e03ffd75cca1adcca044f52fb58c4e63ea4b85348`  
**Source HEAD yang dicatat dalam evidence MT5:** `b9f89cbe4e120ed713feeabd9cfa6804e00cad4e3e16adc29cfaf526ef127bcf` (source MQL5 tree dinyatakan tidak berubah sejak baseline; hash file teruji dicatat terpisah)  
**PR documentation HEAD pada saat rekonsiliasi:** `85552de84072f040f81d2242bc089bfcb12bd558e1e3c21c34772304338c5d2e`  
**Batas audit:** source/evidence tidak diklaim sebagai hasil compile independen; commit dokumentasi sesudah source snapshot harus dibedakan dari source snapshot yang diuji.  
**Tanggal audit:** 22 Desember 2026  
**PR terkait:** [#5 — G-22: migrate parameter hash to scaled-integer V2](https://github.com/yudhaforex88-cmyk/goldscalper-ea/pull/5) (OPEN, DRAFT; base `build/b0-foundation`)  
**Jenis audit:** audit source, kontrak, CI evidence, kesiapan build MT5, telemetry, dan repository governance.  
**Perubahan kode strategi:** tidak dilakukan oleh audit ini.  
**Bukti MT5 Owner:** diterima dan direkam; source file SHA-256 serta versi/build MetaEditor dan terminal kini tercatat dalam evidence record. Bukti tetap berstatus owner-supplied, bukan reproduksi auditor independen.

---

## Revision note — owner-supplied MT5 evidence and source/build binding (2026-12-22)

Laporan ini pertama kali dibuat terhadap source baseline `925f910f09dc2ee178418d7e03ffd75cca1adcca044f52fb58c4e63ea4b85348`. Setelah Owner menyerahkan evidence lanjutan, record `docs/audit/evidence/MT5-G22-COMPILE-PARITY-2026-12-22.md` kini mencatat SHA-256 untuk tiga file MQL5 yang diuji, MetaEditor dan terminal `5.0.0.6410`, serta compile terbaru: `GoldScalper.mq5` 0 errors/0 warnings (1017 ms) dan `ParamHashParity.mq5` 0 errors/0 warnings (784 ms). Record juga mencatat lima V2 hashes, ULP boundary checks, dan PASS pada MT5 Journal.

Source MQL5 tidak berubah antara baseline `925f910f...` dan source HEAD `b9f89cbe4e120ed713feeabd9cfa6804e00cad4e3e16adc29cfaf526ef127bcf`; commit setelah baseline tersebut sampai `b9f89cbe...` hanya memperbarui dokumentasi/evidence. Evidence record mengikat hasil compile ke file hashes dan build yang dicatat. Batasan tetap: transcript berasal dari Owner, bukan raw binary log yang dikumpulkan auditor atau compile yang direproduksi secara independen. Dengan demikian, source/build traceability yang sebelumnya hilang telah dilengkapi pada tingkat evidence yang disediakan, tanpa mengubah statusnya menjadi independent reproduction.

---

## 0. Executive verdict

**Verdict keseluruhan: BELUM LAYAK UNTUK MERGE / BELUM LAYAK SEBAGAI EA TRADING.**  
**Verdict terbatas G-22 parameter identity: SOURCE + PYTHON-CI PASS; OWNER-SUPPLIED MQL5 COMPILE + RUNTIME PARITY PASS; SOURCE FILE HASHES AND TOOL BUILDS RECORDED, WITH OWNER-SUPPLIED EVIDENCE LIMITATION.**

Branch ini menunjukkan implementasi G-22 V2 yang secara dokumentasi dan source telah konsisten untuk ruang lingkup identitas parameter: 11 parameter optimisasi diserialisasi sebagai scaled integers, skala/vector berada dalam shared MQL5 header, dan Python membaca kontrak tersebut. CI run #243 pada PR documentation HEAD `85552de...` berstatus SUCCESS; setelah rekonsiliasi laporan, CI run #244 berjalan pada commit laporan terbaru dan statusnya masih queued pada waktu pemeriksaan. Evidence MT5 owner-supplied mencatat compile `GoldScalper.mq5` dan `ParamHashParity.mq5` masing-masing 0 errors/0 warnings, lima V2 vectors dan ULP boundary checks PASS, tiga source-file SHA-256, serta MetaEditor/terminal build `5.0.0.6410`. Evidence ini mengikat hasil ke source file hashes dan build yang dicatat, tetapi bukan raw binary logs yang dikumpulkan auditor atau kompilasi yang direproduksi secara independen. Source EA tetap berstatus SKELETON; modul Market, Signal, Filters, Risk, Trade, dan indikator fractal untuk perilaku strategi masih berupa stub/TODO.

Pada snapshot PR yang direkonsiliasi, PR #5 tetap OPEN dan DRAFT. Deskripsi PR sekarang sudah memuat hasil compile/parity MT5, source file SHA-256, dan MetaEditor/terminal build 5.0.0.6410. Karena itu, pernyataan lama bahwa deskripsi PR belum direkonsiliasi tidak lagi berlaku. Provenance fixture .set, maintainability shared-contract loader, dan review formal GitHub tetap merupakan item terpisah.

### 0.1 Verdict per workstream

| Workstream | Verdict | Batas / alasan |
|---|---|---|
| A. Scope & architecture readiness | **PARTIAL / BLOCKED FOR TRADING** | Arsitektur dan ownership terdokumentasi; executable strategy modules belum diimplementasikan. Banyak keputusan G-01..G-30 tetap OPEN. |
| B. G-22 hash contract | **PASS — STATIC/PYTHON** | V2 canonical payload, 11-field membership, shared scales/vectors, rejection tests dan Python suite tampak konsisten. |
| C. MQL5 compile/runtime parity | **PASS — OWNER EVIDENCE RECORDED** | Source file SHA-256 values and MetaEditor/terminal build `5.0.0.6410` are recorded with both successful compiles and five V2 runtime vectors + ULP checks. Evidence is owner-supplied, not independently reproduced. |
| D. Risk & execution safety | **NOT IMPLEMENTED / BLOCKED** | RiskGate, LotCalculator, EquityGuard, OrderExecutor, BasketManager, ExitManager masih skeleton. |
| E. CSV/data provenance | **PARTIAL; BLOCKER BEFORE DATA USE** | G0 snapshot/manifest ada; CSV serialization/error accounting belum robust. G1–G4 belum diimplementasikan. |
| F. Tests & CI | **PASS FOR CONFIGURED CI ONLY** | Python syntax, include lint, pytest sukses. Tidak membuktikan kompilasi MQL5, tester behavior, order safety atau strategy performance. |
| G. Governance/repository | **PARTIAL** | PR #5 masih Draft; deskripsi PR sudah memuat evidence terbaru, tetapi laporan audit ini perlu rekonsiliasi metadata historis dan belum ada review submission formal. Pemeriksaan branch protection/ruleset tidak disimpulkan dari koneksi ini. |

---

## 1. Identitas snapshot dan audit basis

### 1.1 Verified snapshot [V]

- Source baseline yang menjadi basis audit awal adalah `925f910f09dc2ee178418d7e03ffd75cca1adcca044f52fb58c4e63ea4b85348`; jangan menyebutnya sebagai branch HEAD saat ini.
- PR documentation HEAD pada saat rekonsiliasi adalah `85552de84072f040f81d2242bc089bfcb12bd558e1e3c21c34772304338c5d2e`.
- Commit subject: `fix: preserve version provenance mirror and reject negative zero`.
- Commit timestamp: 2026-12-21 13:22:53 UTC.
- Parent: `6f49a0a3e17a4b8d050985078937bac0a4c6213a592383f1bf11918b292a2781`.
- Recursive tree tidak terpotong; 28 file source `.mq5/.mqh` teridentifikasi.
- PR #5: title G-22 migration; OPEN, DRAFT; base `build/b0-foundation`; head `85552de84072f040f81d2242bc089bfcb12bd558e1e3c21c34772304338c5d2e`; 50 commits and 18 changed files at the 2026-12-22 reconciliation snapshot. These counts can change if the PR moves.
- Root repository metadata melaporkan bahasa utama MQL4, tetapi source tree EA yang diperiksa berlokasi di `goldscalper-ea/src/MQL5/` dan terdiri dari 28 file MQL5. Bahasa utama GitHub merupakan metadata klasifikasi repo, bukan bukti bahwa EA ditulis untuk MT4. Jangan gunakan label bahasa itu sendirian sebagai finding defect.
- Branch metadata menunjukkan branch tidak protected. Endpoint branch-protection terpisah tidak dapat dibaca oleh integrasi audit (HTTP 403); status ruleset/required checks tingkat repository tidak dinyatakan.

### 1.2 Perubahan riwayat CI yang harus dibaca dengan benar [V]

- CI run #235 pada source baseline `925f910f...`: **SUCCESS** (historical baseline run; not the current documentation HEAD check).
- CI run #243 pada PR documentation HEAD `85552de...`: **SUCCESS**. Workflow run #243 is a push-triggered CI run associated with PR #5; it verifies the configured Python/source-lint workflow, not MetaEditor compilation.
- CI run #234 pada commit parent `6f49a0a3...`: **FAILURE**.
- CI run #216 pada commit sebelumnya dalam rangkaian perubahan: **FAILURE**.
- Rangkaian percobaan antara #216–#234 mencakup sejumlah failure/cancelled. Status tersebut historis dan tidak boleh dilaporkan sebagai status CI HEAD.
- CI #235 job `python-and-source-lint` sukses untuk:
  1. checkout,
  2. setup Python 3.13,
  3. Python syntax compile,
  4. MQL5 include dependency lint,
  5. pytest.
- CI #243 pada documentation HEAD sukses. PR/evidence sebelumnya melaporkan 42 Python tests passed dan include lint mencakup 28 source files; CI workflow tidak menyediakan MetaEditor compile. Status run #243 tidak boleh ditafsirkan sebagai bukti trading behavior atau MQL5 compile.

---

## 2. Temuan audit

Severity:
- **Critical**: menimbulkan risiko langsung atau kontrak penting tidak dapat dipercaya.
- **High**: harus diselesaikan sebelum batch/gerbang terkait.
- **Medium**: perlu ditutup sebelum penggunaan data/produksi tahap terkait.
- **Low**: dokumentasi/maintainability.

### AUD-22-01 — MQL5 compile dan runtime parity; source/build binding pada evidence owner
**Severity:** MEDIUM  
**Classification:** [V] owner-supplied MT5 log; provenance limitation [V]  
**Status:** CLOSED FOR THE RECORDED EVIDENCE — compile/parity PASS and source file hashes/tool builds recorded. Independent reproduction remains outside this evidence record.

**Evidence**
- Latest Owner-supplied compile record reports `GoldScalper.mq5`: `0 errors, 0 warnings`, 1017 ms, and `ParamHashParity.mq5`: `0 errors, 0 warnings`, 784 ms.
- Evidence record identifies MetaEditor and MT5 terminal as version/build `5.0.0.6410` and records SHA-256 values for the tested MQL5 source files.
- MT5 evidence record reports five V2 vector PASS results; the evidence document separately records the Journal event time `2026-12-22 10:49:46.351` and B0 initialization at `10:50:12.626`. Avoid retaining the earlier `08:12:50` time from the prior transcript as if it described this latest run.
- The script prints: `PASS: all 5 V2 SHA-256 vectors and ULP boundaries matched Python.`
- Journal records `GoldScalper` loaded successfully and B0 initialized with param hash `0f89c29664b88d84bae0c0e7334e4a5bbaf9dc9028e38ed684de9ddaf00b32f7`.
- Evidence transcript is preserved at `docs/audit/evidence/MT5-G22-COMPILE-PARITY-2026-12-22.md`.
- The CI workflow itself still does not run MetaEditor; the MT5 evidence is supplied separately by the Owner.

**Impact / disposition**
The evidence record now contains source file SHA-256 values and the MetaEditor/terminal version/build, and the latest recorded compile/parity results are PASS. This closes the previously identified missing-field traceability action for the Owner-supplied evidence. It does not convert the evidence into an independent reproduction or raw log capture. No repeat compile is required solely to recreate the supplied PASS result; any future source change must produce fresh evidence bound to that source.

### AUD-22-02 — Perluasan pengujian batas numerik di luar rentang parameter saat ini
**Severity:** LOW  
**Classification:** [I] — rekomendasi cakupan uji, bukan defect teramati.  
**Status:** NON-BLOCKING FOLLOW-UP — current G-22 vectors and exercised ULP checks have runtime PASS evidence.

**Evidence**
- `GS_ScaledInteger` di `Core/Utils.mqh` mengalikan `double` dengan scale, menghitung `MathRound`, membaca union bits, membandingkan unsigned distance <= 1 ULP, lalu mengkonversi ke `long`.
- Python memakai `float`, `math.floor(scaled + 0.5)`, ordered-bit mapping dan signed 64-bit check.
- Implementasi MQL5 secara eksplisit menolak sign bit (nilai negatif dan negative zero), sesuai rentang optimized doubles saat ini.

**Audit reasoning**
Log MT5 yang diberikan sekarang membuktikan paritas untuk lima golden vectors dan boundary checks yang dijalankan oleh script aktif (termasuk accepted/rejected ULP cases dan negative zero sebagaimana didefinisikan pada source test script). Dengan demikian, dugaan bahwa runtime parity sama sekali belum teruji sudah tidak berlaku. Pengujian tambahan signed-64 boundary, subnormal dan kedua arah satu-ULP dapat memperluas robustness jika canonicalizer kelak digeneralisasi, tetapi bukan defect teramati atau blocker untuk vektor parameter G-22 saat ini.

**Recommended improvement (non-blocking)**
Tambahkan test vector signed-64 limits, subnormal/zero, dan satu-ULP bawah/atas jika kontrak canonicalizer diperluas ke domain numerik yang lebih luas. Jangan mengubah aturan A07 hanya untuk menambah kasus uji.

### AUD-22-03 — G-22 shared header sudah dipakai dua sisi, tetapi parser Python bukan parser preprocessor C
**Severity:** MEDIUM  
**Classification:** [V]  
**Status:** OPEN — maintainability/contract-integrity.

**Evidence**
- `ParamHashContract.mqh` merupakan sumber konstanta skala, versi, vector input, dan expected hash.
- `tools/param_hash.py` membaca header sebagai teks memakai regex untuk macro tertentu.
- MQL5 mengonsumsi header melalui `#include`.
- Parser Python memvalidasi versi/scales/vectors ada dan vector berurutan; mapping canonical key→macro ditulis eksplisit dalam Python.

**Impact**
Header ini efektif sebagai single source untuk angka/hash/vector saat ini, tetapi perubahan bentuk macro, ekspansi macro, conditional compilation, atau nama macro dapat membuat loader gagal. Itu fail-closed untuk beberapa kondisi, tetapi mapping key ke nama macro tetap duplikat antar bahasa. Ini lebih rapuh daripada generator/manifest formal.

**Minimal closure**
Pertahankan kontrak sederhana dan regex fail-closed, atau pada batch tooling berikutnya pindahkan daftar parameter ke manifest netral yang menghasilkan header MQL5 + modul Python. Jangan memperluas parser regex menjadi pseudo-preprocessor. Tambahkan test yang sengaja menghapus/menggandakan macro dan memastikan build/test gagal jelas.

### AUD-22-04 — Versi software mirrored konsisten pada HEAD, tetapi perlu satu kontrak generator jangka panjang
**Severity:** LOW  
**Classification:** [V]  
**Status:** CLOSED FOR THIS HEAD; improvement optional.

**Evidence**
- `VERSION` tercatat `1.1.0`.
- `GS_EA_VERSION` pada `Constants.mqh` tercatat `1.1.0`.
- `#property version` pada entrypoint adalah `1.100`, selaras dengan pemetaan MQL5 Market MAJOR.MINORPATCH.
- Python `DEFAULT_EA_VERSION` tercatat `1.1.0`.
- `tests/python/test_version_contract.py` menegakkan keselarasan ini.
- PR #5 mencatat perbaikan version provenance mirror pada commit akhir.

**Disposition**
Tidak ada mismatch versi aktif yang ditemukan pada HEAD yang diaudit. Jangan membawa failure run #234 sebagai finding aktif pada HEAD terbaru; run #235 menguji commit perbaikan.

### AUD-22-05 — Fixture .set masih belum terbukti berasal dari ekspor MT5 nyata
**Severity:** MEDIUM  
**Classification:** [V]  
**Status:** OPEN — blocking claim of genuine MT5 fixture provenance, not blocking deterministic unit tests.

**Evidence**
- Lima fixture `tests/fixtures/param_hash/case_01.set` sampai `case_05.set` dipakai sebagai deterministic parity inputs.
- `docs/param-hash.md` dan ADR-002-A07 dengan tepat menyatakan asal fixture belum diverifikasi sebagai ekspor asli MT5.
- Test mencakup off-grid `MinSwingM5Atr=0.25`, dan nilainya disimpan tanpa rounding sesuai DEC-04.

**Impact**
Fixture cukup untuk deterministic canonicalization test tetapi bukan bukti kompatibilitas penuh dengan file .set yang benar-benar diekspor terminal MT5.

**Minimal closure**
Ekspor minimal satu file .set dari MT5 dengan input yang dikendalikan; catat versi terminal, parameter source, encoding/BOM, dan SHA-256 file. Untuk lima fixture, masing-masing perlu metadata asal atau label jelas sebagai synthetic test vector.

### AUD-STRAT-01 — Seluruh modul inti trading masih SKELETON
**Severity:** CRITICAL FOR TRADING READINESS  
**Classification:** [V]  
**Status:** EXPECTED B0 SCOPE; BLOCKS ANY STRATEGY/BACKTEST/PAPER/LIVE CLAIM.

**Evidence**
- `README.md` menyatakan “Status: SKELETON” dan mengingatkan source belum mengimplementasikan spesifikasi perdagangan.
- `GoldScalper.mq5` hanya:
  - load input Config,
  - hitung constants/logic/parameter hashes,
  - inisialisasi CSV,
  - tulis config snapshot,
  - tulis run manifest saat deinit.
- `OnTick()` kosong untuk keputusan trading; komentar menyatakan B0 tidak memiliki trading decisions atau order execution.
- File `AccountProfile`, Filter, PivotReader, StructureM5, ZoneEngine, EquityGuard, LotCalculator, RiskGate, ModeSwitch, PatternM5, ScoreM30, SignalBuilder, BasketManager, ExitManager, OrderExecutor berisi header tanggung jawab, status SKELETON, dan TODO.
- `PivotFractal.mq5` memiliki buffer/plot declaration tetapi implementasi setup buffer dan deteksi pivot belum dibuat; komentar TODO masih ada.

**Impact**
Branch ini bukan EA gold scalper yang dapat dievaluasi kualitas strategi atau eksekusi. Compile sukses (bila kelak dibuktikan) hanya membuktikan skeleton bootstrap bisa dikompilasi.

**Disposition**
Bukan defect G-22 dan bukan alasan untuk mengubah aturan strategi. Ini status scope B0 yang telah dinyatakan secara eksplisit. Namun label release/merge tidak boleh menyiratkan EA telah siap trading. B2–B6 harus selesai sesuai ADR/hold points sebelum strategy tester performance atau demo/live claims.

### AUD-STRAT-02 — Keputusan strategi OPEN harus tetap menjadi hard gate
**Severity:** HIGH  
**Classification:** [V]  
**Status:** OPEN — blocks dependent implementation batches.

**Evidence**
Decision register pada HEAD menunjukkan:
- G-14 APPROVED dan telah diinkorporasikan ke ADR-002 §5.3/riwayat amandemen.
- G-22 APPROVED dan telah diinkorporasikan lewat ADR-002 §8.4/A07.
- G-01..G-13 tetap OPEN.
- G-15..G-21 tetap OPEN.
- G-23..G-30 tetap OPEN.
- README dan ADR-002 menyatakan ADR-002 sebagai sumber normatif, sementara proposal lain tetap non-normatif sampai persetujuan/incorporation.

**Impact**
Jangan mengisi nilai default atau memilih kebijakan secara implisit untuk ATR, rollover, geometri zona, TP/BE/R, scoring, sesi/spread/margin, request hash/slippage, equity cashflow, zone lifecycle, basket terminal semantics, Friday close, statistical thresholds, sample unit, holdout/split, log_floor, MinRR owner, dan TradePlan/ExitManager shared calculation.

**Minimal closure**
Gunakan decision register sebagai blocking checklist batch; setiap keputusan harus di-owner-approve, dimasukkan ke ADR-002, lalu ditambah skenario uji sebelum kode terkait ditulis.

### AUD-DATA-01 — CsvWriter belum menghasilkan CSV robust untuk semua nilai konteks
**Severity:** HIGH  
**Classification:** [V]  
**Status:** OPEN — blocks trust in telemetry as evaluation dataset.

**Evidence**
- `src/MQL5/Include/GoldScalper/Logging/CsvWriter.mqh` membangun row sebagai concatenated string dengan pemisah `;` dan menulisnya manual.
- `GS_SafeToken` hanya mengganti spasi, slash, dan backslash pada run_id; tidak melakukan CSV quoting/escaping pada field lain.
- Field broker, server, symbol, history_source, tester_model dapat menjadi string. Jika mengandung delimiter, quote atau newline, row dapat rusak secara struktural.
- Writer menaikkan `g_gs_log_errors` saat `FileOpen` menghasilkan `INVALID_HANDLE`, tetapi tidak memeriksa hasil penulisan header/row, `FileFlush`, atau error state sebelum close.
- Writer menulis dengan `FILE_CSV` tetapi menyatukan seluruh row dalam satu string dan menambahkan delimiter sendiri; perilaku harus diverifikasi pada runtime MT5 untuk memastikan tidak terjadi quoting/escaping ganda atau asumsi delimiter yang keliru.
- `history_gap_count=-1` dan `history_quality_note=NOT_ASSESSED_B0` secara eksplisit merupakan sentinel/status belum dinilai, bukan data terukur.

**Impact**
CSV G0 tidak boleh diperlakukan sebagai dataset valid tanpa validator schema/row integrity. Kesalahan logging tidak boleh mengubah trading state (prinsip benar), tetapi error harus tercatat akurat.

**Minimal closure**
1. Implementasikan writer field-aware dengan escaping sesuai CSV delimiter/quote/newline.
2. Periksa error tulis/flush/close dan hitung error per jenis; pertahankan logging fail-passive.
3. Buat tes serialisasi round-trip untuk delimiter, quote, CR/LF, UTF-8/non-ASCII, empty, long values, file append, header tunggal, multi-instance/concurrency.
4. Validasi output aktual MT5 dengan Python CSV parser sebelum dataset ingestion.
5. Jangan mengubah hash payload G-22 sebagai bagian dari perbaikan CSV.

### AUD-DATA-02 — Snapshot telemetry masih memiliki keterbatasan presisi/provenance yang harus dipertahankan sebagai caveat
**Severity:** MEDIUM  
**Classification:** [V]  
**Status:** OPEN — blocks high-confidence dataset identity.

**Evidence**
- config snapshot memformat beberapa harga/spec menggunakan `_Digits`/2 desimal, termasuk point, tick_size, tick_value.
- history interval ditulis sampai presisi menit (bukan detik/tick coverage).
- `history_gap_count` ditulis -1; note `NOT_ASSESSED_B0`.
- Tester model/history source berasal dari input deklaratif; nama input bukan bukti sumber sebenarnya.
- run_id menggunakan symbol + TimeLocal detik + GetTickCount; uniqueness/collision behavior lintas terminal/instance belum diuji.
- G0 writer saat ini hanya membuat config_snapshot dan run_manifest; G1–G4 belum aktif.

**Impact**
File snapshot berguna untuk debugging bootstrap, tetapi belum memenuhi semua dimensi kompatibilitas data/market-spec dan bukan bukti kelengkapan history. Jangan pooling atau memilih hasil hanya dari G0 record.

**Minimal closure**
Simpan presisi mentah sesuai contract/field-specific precision; capture symbol/account/tick properties lengkap; simpan exact run UTC/time source; validasi history range/gaps terpisah; catat source provenance secara terverifikasi; dan uji collision/concurrent run IDs. Semua perubahan skema mengikuti ADR-002.

### AUD-TEST-01 — Python test suite baik untuk G-22, tetapi tidak menguji strategy modules
**Severity:** MEDIUM  
**Classification:** [V]  
**Status:** OPEN — blocks functional implementation acceptance, not G-22 Python CI.

**Evidence**
- 42 tests dilaporkan sukses pada CI #235.
- Isi suite yang diperiksa dominan menguji .set parser, G-22 payload/hash, shared vectors, negative-zero/ULP, encoding, duplicate/unknown keys, version mirror.
- `test_placeholder.py` tetap ada sebagai placeholder test file.
- `tests/scenarios.md` mencantumkan scenario references, tetapi belum ada implementasi Market→Signal→Risk→Trade untuk diuji.

**Impact**
Jumlah tes tidak boleh dianggap ukuran coverage strategi. Unit test kontrak parameter tidak membuktikan determinisme pivot, non-repaint, zone state transitions, signal rejection reasons, lot/risk limits, cancel-before-fill, partial-fill handling, SL protection, TP/BE, ataupun Friday/news exit precedence.

**Minimal closure**
Setiap batch B1–B6 wajib menambah deterministic MQL5 test script dan Strategy Tester scenario untuk behavior yang benar-benar diimplementasikan; tambah Python tests hanya untuk fungsi tooling pure. Simpan log dan artifact tester per commit.

### AUD-BUILD-01 — Build pipeline belum memiliki compiler MQL5 di CI
**Severity:** HIGH  
**Classification:** [V]  
**Status:** OPEN — blocks automated compile gate.

**Evidence**
- `.github/workflows/ci.yml` hanya menggunakan `ubuntu-latest` + Python.
- Komentar workflow menyatakan MetaEditor compile lokal Windows sampai self-hosted Windows runner berisi MetaEditor64 disiapkan.
- `scripts/compile_mql5.ps1` adalah skrip lokal yang memerlukan path MetaEditor64; memeriksa log dengan teks `0 errors` dan `0 warnings`.

**Impact**
Compile correctness tidak terlindungi oleh automated PR gate. Saat ini ini bukan kegagalan build yang terbukti, tetapi ketiadaan gerbang yang diperlukan untuk perubahan MQL5.

**Minimal closure**
Pilihan pertama: sediakan runner Windows berizin dengan MetaEditor64, compile entrypoint + test script, arsipkan log dan .ex5, dan verifikasi SHA source. Pilihan kedua: pertahankan owner compile sebagai mandatory manual check dengan evidence commit-bound sebelum merge. Jangan laporkan Python CI sebagai compile pass.

### AUD-REPO-01 — Dokumen audit lama memiliki scope dan baseline yang tidak sama dengan branch G-22
**Severity:** MEDIUM  
**Classification:** [V]  
**Status:** OPEN — documentation freshness.

**Evidence**
- `docs/audit/independent-audit-handoff.md` masih menyatakan branch utama audit `build/b0-foundation`, PR #3 dan status remediation yang berasal dari 19–21 Desember.
- `wp-09-repository-inventory-2026-12-21.md` mengikat inventaris ke `build/b0-foundation` dan commit dasar lama.
- `wp-11-documentation-reconciliation-2026-12-21.md` menyatakan branch/base lama dan status G-22 numeric scales masih pending dalam snapshot WP-11 sebelum A07/G-22 migration.
- `independent-audit-report-2026-12-19.md` menyatakan semua decision register OPEN pada tanggal audit sebelumnya; itu adalah kondisi historis, bukan state 22 Desember.
- Dokumen-dokumen tersebut masih bermanfaat untuk histori, tetapi tidak boleh dipakai sebagai status branch G-22 terkini tanpa addendum.

**Minimal closure**
Pertahankan dokumen historis tidak diubah. Tambahkan laporan ini sebagai addendum yang terikat SHA dan update index/README audit di branch yang sesuai. Setiap laporan berikutnya mencatat branch, exact SHA, tanggal, dan test evidence.

### AUD-REPO-02 — ZIP historis harus tetap dipisahkan dari working source
**Severity:** MEDIUM  
**Classification:** [V]  
**Status:** CONTROL CONFIRMED; revalidation of archive contents not repeated in this audit.

**Evidence**
- Root tree masih menyertakan `goldscalper-ea.zip`.
- Dokumen WP-09 menyatakan ZIP merupakan snapshot 18 Desember dengan embedded `.git`, berbeda dengan project HEAD; keputusan DEC-09 adalah mempertahankan sebagai temporary historical snapshot dan tidak mengekstrak/overwrite/memindah/menghapus tanpa keputusan owner baru.
- Audit ini tidak mengunduh atau membongkar ZIP ulang; pernyataan detail arsip merujuk inventaris WP-09 sebelumnya.

**Disposition**
Jangan ekstrak ke working tree aktif atau menimpa file source. Tidak ada tindakan archive yang dilakukan dalam audit ini.

---

## 3. Pemeriksaan rinci G-22

### 3.1 Yang sudah konsisten pada source [V]

1. `ParamHashContract.mqh` mendefinisikan `GS-PARAM-HASH-V2`, 11 scale macros, 5 input vectors dan 5 expected SHA-256.
2. MQL5 `Core/Utils.mqh` memakai scale macros dan membangun payload berversi dengan 11 field dalam canonical order.
3. Python `tools/param_hash.py` membaca version/scales/vectors dari header tersebut; tidak menyimpan salinan angka/vector terpisah.
4. Payload V2 tidak memasukkan constants_hash, EA/fractal version, HistorySource atau TesterModel.
5. `.set` parser menerima 11 optimized input + 2 provenance inputs, tetapi provenance tidak masuk payload.
6. Duplicate optimized key, alias collision, unknown assignment key, missing input, non-finite values, negative zero, integer fractional values dan >1 ULP ditolak pada tests.
7. Case_05 mempertahankan `MinSwingM5Atr=0.25` tanpa rounding; hash canonical menjadi scaled integer 25. Ini konsisten dengan DEC-04 dan A07.
8. Version mirror untuk project VERSION, GS_EA_VERSION, #property version dan Python default diuji oleh test.

### 3.2 Keputusan G-22 yang dianggap normatif

- Integer scale = 1.
- MinSwingH1Atr = 10.
- MinSwingM5Atr = 100.
- BreakBufferAtr = 100.
- MinRR = 10.
- SLBufferAtr = 100.
- NewsSLFactor = 10.
- Exactly 11 optimized fields; stable canonical ordering.
- UTF-8, LF-delimited payload dengan trailing LF.
- SHA-256.
- Double acceptance uses scaled binary64 and max one-ULP distance to nearest integer.
- No decimal rounding / fixed epsilon.
- Negative values, negative zero, non-finite and overflow rejected.
- .set off-grid value remains preserved; optimizer grid validation remains separate.
- Parameter hash excludes provenance and software versions.

### 3.3 G-22 remaining acceptance gates

- [x] Owner-supplied MetaEditor compile for EA source: 0 errors / 0 warnings.
- [x] Owner-supplied MetaEditor compile for parity script: 0 errors / 0 warnings.
- [x] Execute MT5 parity script: all five V2 hashes and ULP boundary checks PASS.
- [ ] Bind the supplied evidence to source checkout SHA and record MetaEditor/terminal build.
- [x] Runtime ULP checks are evidenced for the cases exercised by the current parity script; broader numeric-boundary expansion is non-blocking.
- [ ] Genuine .set export evidence or explicitly retain synthetic/unverified fixture status.
- [ ] Complete independent reviewer acceptance before PR #5 leaves draft.

---

## 4. Batch readiness and blockers

| Batch | Status at audited HEAD | Required before start/closure |
|---|---|---|
| B0 / G-22 | **PARTIAL — Python/CI + owner MT5 compile/parity PASS; provenance and fixture origin caveats remain** | Bind supplied log to source SHA/tool builds; preserve fixture provenance label |
| B1 account/time | **BLOCKED** | G-02, G-06, G-09, G-21 as relevant; exact rollover/session policy |
| B2 pivot | **BLOCKED** | G-01 and pivot timeframe/period policies; implement closed-bar/no-repaint tests |
| B3 zone/mode | **BLOCKED** | G-03, G-10, G-11, G-16, G-17 |
| B4 signal | **BLOCKED** | G-04, G-05, G-15, G-18, G-28, G-29 plus confirmed G-14 |
| B5 filters/risk | **BLOCKED** | G-06, G-09, G-13 and complete approved guard/risk policy |
| B6 trade execution | **BLOCKED** | G-04, G-07, G-19, G-20, G-21, G-30 and executable invariants |
| B7 pipeline/evaluation | **BLOCKED** | G-08, G-12, G-23, G-25, G-26, G-27; CSV validation/telemetry trust |
| B8 optimize/forward | **BLOCKED** | All prior gates; frozen research acceptance thresholds and robust OOS/holdout evidence |

Batch readiness is not a strategy owner approval. Open decisions remain open until explicit owner action and incorporation into ADR-002.

---

## 5. Action register

| Priority | Action | Owner | Evidence required |
|---|---|---|---|
| P0 | Bind the supplied MT5 compile/parity log to exact source SHA and record MetaEditor/terminal build | Project Owner / MT5 operator | Checkout SHA or source file hashes + tool build metadata |
| P0 | Keep PR #5 draft until independent audit and all B0 conditions are reviewed | Project Owner | PR metadata/review |
| P1 | Add robust MQL5 CSV writer serialization and IO error tests | Engineering | MT5 output + parser round trip |
| P1 | Reconcile audit index/README with current branch and this addendum | Engineering/docs owner | Link check + commit |
| P1 | Add real MT5 exported .set fixture or keep explicit synthetic provenance label | Project Owner | Export details + SHA-256 |
| P1 | Keep G-01..G-30 OPEN items as implementation gates | Strategy Owner | Approved decisions incorporated into ADR-002 |
| P2 | Consider a generated neutral parameter manifest to remove mapping duplication | Engineering | generator parity tests |
| P2 | Add automated Windows MetaEditor runner or a mandatory manual compile gate | Engineering/Owner | CI artifact or signed-off manual evidence |

---

## 6. Scope limitations

1. Source/document/CI inspection was performed through the GitHub connection; the audit agent did not itself operate a local MT5 terminal. Separate owner-supplied MetaEditor/MT5 output is recorded in `docs/audit/evidence/MT5-G22-COMPILE-PARITY-2026-12-22.md`.
2. The supplied output demonstrates both MQL5 compile passes and runtime parity for five V2 vectors plus the ULP checks exercised by the script. The exact compiled checkout SHA and MetaEditor/terminal build identifiers are not present in that log.
3. No actual trade execution, Strategy Tester backtest, optimization, forward test, broker execution, spread/slippage behavior, or strategy risk behavior is claimed tested.
4. Branch-protection endpoint access returned HTTP 403; no assertion is made about protected branch/ruleset state.
5. ZIP archive contents were not re-extracted in this audit; details rely on the earlier WP-09 inventory.
6. Previous audit reports and remediation registers remain historical records, not live truth for this branch unless revalidated against the exact HEAD.

---

## 7. Final conclusion

**G-22 migration is materially implemented; Python/CI checks pass, and the Owner-supplied MT5 log demonstrates both MetaEditor compiles and runtime parity for all five V2 vectors plus the exercised ULP checks. The remaining G-22 evidence caveat is that the log does not bind those results to the audited source SHA or record MetaEditor/terminal build identifiers.**

**The repository remains a B0 skeleton. It is not an executable GoldScalper trading EA and must not be described as ready for backtest strategy evaluation, demo trading, or live use.** This status is explicitly aligned with README and the current entrypoint/module source, not inferred from file count or metadata.

Do not merge PR #5 until:
1. the supplied MetaEditor/MT5 evidence is bound to the exact source SHA and tool builds;
2. independent audit findings are reviewed and dispositioned;
3. fixture provenance is correctly labeled;
4. the PR remains within its G-22 scope without strategy logic changes.

This report does not authorize strategy rule changes, defaults for OPEN decisions, branch merges, archive cleanup, or trading code implementation.
