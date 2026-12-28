> **Status: RINGKASAN TURUNAN — BUKAN SUMBER NORMATIF TERPISAH.** ADR-002 §7 adalah sumber normatif prinsip dan aturan CSV; dokumen ini merangkum skema dan implementasi yang benar-benar tersedia. G-22 identity/precision telah disetujui dan diinkorporasikan ke ADR-002 §8.4 melalui A05/A07. A01–A04 dan A06 tetap DRAFT/PROPOSED untuk lingkup yang belum diinkorporasikan. Perubahan arti/skema harus mengikuti approval dan migration process; ringkasan ini tidak memberi persetujuan schema baru.

# Kontrak CSV — mengikuti ADR-002 §7

CSV adalah telemetry/dataset evaluasi, bukan bagian dari mesin keputusan. EA dan indikator MT5 hanya merekam fakta, parameter, keputusan, alasan, dan outcome. Pipeline Python terpisah memvalidasi, menggabungkan, memberi label split, mengevaluasi, dan menghasilkan kandidat `.set`.

## Sumber dan periode data

- Data awal dibangun dari backtest historis MT5 Strategy Tester dengan cakupan target **3-5 tahun**.
- Pilih rentang terpanjang yang kualitas tick/bar, spread, dan data simbolnya dapat dipertanggungjawabkan. Catat gap dan keterbatasan data pada manifest; jangan mengisi data yang tidak tersedia dengan asumsi.
- Backtest menghasilkan CSV mentah. Python tidak menggantikan Strategy Tester dan tidak merekonstruksi keputusan EA yang tidak tercatat.
- Catat seluruh sinyal yang dievaluasi, termasuk yang ditolak dan alasan penolakannya; dataset tidak boleh hanya berisi trade yang berhasil dieksekusi.

## Identitas, provenance, dan relasi

Semua kelompok memiliki `schema_version`, `run_id`, `ea_version`, `param_hash`, `logic_hash`, dan `constants_hash`. Data indikator juga mencatat `fractal_version`. `param_hash` mengikuti kanonisasi ADR-002 §8.4 dan harus konsisten antara MQL5 dan Python.

Relasi: `run_id -> zone_id -> signal_id -> basket_id -> ticket`. ID peristiwa pasar harus deterministik sesuai ADR-002 §7.2. Data dengan `logic_hash` atau `constants_hash` berbeda tidak boleh dicampur dalam satu seleksi optimasi.

## Kelompok data

| File/grup | Penulis | Rekaman minimum untuk evaluasi |
|---|---|---|
| `config_snapshot` (G0) | EA saat OnInit | seluruh input optimasi mentah, versi EA/indikator, simbol/timeframe, history source dan model yang dideklarasikan, broker/server, mata uang dan mode akun, spesifikasi simbol, serta param_hash/logic_hash/constants_hash |
| `run_manifest` (G0) | EA saat OnDeinit | waktu mulai/selesai yang diamati EA, sumber data/model yang dideklarasikan, catatan kualitas history, jumlah gap yang diketahui, dan log_errors |
| `zones` (G1) | ZoneEngine | zone_id, pivot asal, tipe, batas, ATR, amplitudo, touch count, umur, status/transisi, waktu break/invalid/lock |
| `signals` (G2) | SignalBuilder | semua kandidat termasuk reject; zone/mode/arah, skor total dan komponen, pola, struktur M5, konteks harga/ATR/spread/sesi/news, keputusan, reject_reason |
| `baskets`, `orders` (G3) | BasketManager, ExitManager, OrderExecutor | OP1/2/3, harga rencana/fill/close, lot, SL/TP, fill/cancel reason, komisi, swap, slippage, MAE/MFE, R, profit/loss, durasi |
| `equity_log` (G4) | EquityGuard | equity awal/akhir, peak, DD, tier pengali, risiko terpakai, DAILY_LOCK, jumlah basket, log_errors |

Nilai mentah dan komponen perhitungan harus disimpan, bukan hanya status lolos/gagal. Termasuk parameter indikator PivotFractal dan nilai yang dipakai EA saat keputusan dibuat.

## Aturan file dan skema

1. Empat blok kolom berurutan: kunci (run_id/id/schema_version), konteks, keputusan, hasil.
2. Setiap file memiliki schema_version major.minor. Tambah kolom di akhir = minor; perubahan arti, penghapusan, atau perubahan urutan = major.
3. Semua file mencatat ea_version dan param_hash; provenance hash lengkap dicatat pada config_snapshot/run_manifest dan dihubungkan dengan run_id.
4. `signals` mencatat penolakan dengan taksonomi tetap ADR-002 §3.3. `log_floor` hanya untuk memperluas telemetry kandidat yang dicatat, bukan mengubah logika strategi.
5. Untuk OP2/OP3 gunakan `op2_struct_time`, `op2_struct_price`, `op3_struct_time`, `op3_struct_price`; jangan gunakan `structure_id_op2/op3` tanpa tabel referensi.
6. `baskets` mencatat `op2_end_reason` dan `op3_end_reason` untuk pending virtual, termasuk FILLED, pembatalan, dan expired. Definisi `tolerance_used` harus eksplisit sebelum kolom dipakai.
7. Tester dan live disimpan terpisah. Kegagalan tulis menaikkan `log_errors`, tidak menghentikan EA atau mengubah keputusan.
8. Python memberi label IS/OOS/holdout berdasarkan tanggal. Tiga bulan terakhir menjadi holdout sampai kandidat final; EA tidak menetapkan split.

## Siklus penggunaan

MT5 Strategy Tester -> CSV mentah -> Python ingest/validasi/join -> evaluasi metrik -> walk-forward/seleksi -> kandidat `.set` -> validasi ulang di Strategy Tester -> forward test. Kandidat hasil optimasi bukan konfigurasi live-ready secara otomatis.

Pada B0, `config_snapshot` ditulis saat OnInit dan `run_manifest` saat OnDeinit. Manifest mencatat waktu mulai/selesai yang diamati EA, sumber data dan model yang dideklarasikan, `history_quality_note=NOT_ASSESSED_B0`, `history_gap_count=-1` (belum dihitung), serta `log_errors`. Rentang yang diamati EA bukan pengganti audit kelengkapan historis; pemeriksaan gap dan kualitas dataset dilakukan pada pipeline data berikutnya.

Rincian normatif field, flush, ID, dan versi mengikuti ADR-002 §7.

## Inventaris aktual G0 B0 — fakta implementasi

Bagian ini adalah inventaris implementasi pada B0, bukan persetujuan atas perubahan kontrak normatif ADR-002. Sumber pemeriksaan: CsvWriter.mqh (writer), Constants.mqh (versi skema), Types.mqh (tipe konfigurasi), serta pemanggil EA GoldScalper.mq5. Urutan field di bawah mengikuti string header yang benar-benar ditulis oleh kode.

**Versi skema G0 saat ini: 1.1** (GS_CSV_SCHEMA_G0). Satu macro yang sama dipakai oleh kedua file. Kedua file ditulis oleh EA B0; kode saat ini belum mengimplementasikan grup G1–G4.

### config_snapshot.csv

**Jumlah kolom header: 32.** param_hash_version berada di kolom terakhir sesuai keputusan Owner 2026-12-23; penambahan append-only mempertahankan G0 schema 1.1.

| # | Field | Representasi | Sumber dan format aktual |
|---:|---|---|---|
| 01 | run_id | string | g_gs_run_id; dibuat EA dari simbol, TimeLocal() (detik), dan GetTickCount(). GS_SafeToken hanya mengganti spasi, slash, dan backslash dengan underscore. |
| 02 | schema_version | string | Macro GS_CSV_SCHEMA_G0, saat ini 1.1. |
| 03 | symbol | string | Argumen symbol; pemanggil EA mengirim _Symbol. |
| 04 | timeframe | string | Argumen timeframe; pemanggil EA mengirim EnumToString(_Period). |
| 05 | ea_version | string | cfg.ea_version; diisi dari GS_EA_VERSION (1.1.0). |
| 06 | fractal_version | string | cfg.fractal_version; diisi dari GS_FRACTAL_VERSION (PF-0.1.0). |
| 07 | param_hash | string | cfg.param_hash; hasil GS_CalculateParamHash. |
| 08 | logic_hash | string | cfg.logic_hash; SHA-256 dari GS_LOGIC_CANONICAL. |
| 09 | constants_hash | string | cfg.constants_hash; SHA-256 dari GS_CONSTANTS_CANONICAL. |
| 10 | fractal_left_h1 | integer | cfg.fractal_left_h1; IntegerToString. |
| 11 | fractal_right_h1 | integer | cfg.fractal_right_h1; IntegerToString. |
| 12 | fractal_left_m5 | integer | cfg.fractal_left_m5; IntegerToString. |
| 13 | fractal_right_m5 | integer | cfg.fractal_right_m5; IntegerToString. |
| 14 | min_swing_h1_atr | decimal | cfg.min_swing_h1_atr; DoubleToString(..., 2). |
| 15 | min_swing_m5_atr | decimal | cfg.min_swing_m5_atr; DoubleToString(..., 2). |
| 16 | break_buffer_atr | decimal | cfg.break_buffer_atr; DoubleToString(..., 2). |
| 17 | score_threshold | integer | cfg.score_threshold; IntegerToString. |
| 18 | min_rr | decimal | cfg.min_rr; DoubleToString(..., 2). |
| 19 | sl_buffer_atr | decimal | cfg.sl_buffer_atr; DoubleToString(..., 2). |
| 20 | news_sl_factor | decimal | cfg.news_sl_factor; DoubleToString(..., 2). |
| 21 | history_source | string | Argumen history_source; pemanggil EA mengirim InpHistorySource tanpa normalisasi di writer. |
| 22 | tester_model | string | Argumen tester_model; InpTesterModel saat Strategy Tester, selain itu literal LIVE. |
| 23 | broker | string | AccountInfoString(ACCOUNT_COMPANY). |
| 24 | server | string | AccountInfoString(ACCOUNT_SERVER). |
| 25 | account_currency | string | AccountInfoString(ACCOUNT_CURRENCY). |
| 26 | account_trade_mode | integer | (int)AccountInfoInteger(ACCOUNT_TRADE_MODE); kode enum numerik, bukan label teks. |
| 27 | account_margin_mode | integer | (int)AccountInfoInteger(ACCOUNT_MARGIN_MODE); kode enum numerik, bukan label teks. |
| 28 | symbol_digits | integer | (int)SymbolInfoInteger(symbol, SYMBOL_DIGITS). |
| 29 | point | decimal | SymbolInfoDouble(symbol, SYMBOL_POINT) diformat dengan _Digits. |
| 30 | tick_size | decimal | SymbolInfoDouble(symbol, SYMBOL_TRADE_TICK_SIZE) diformat dengan _Digits. |
| 31 | tick_value | decimal | SymbolInfoDouble(symbol, SYMBOL_TRADE_TICK_VALUE) diformat dengan 2 digit desimal. |
| 32 | param_hash_version | string | Macro GS_PARAM_HASH_VER, bersumber dari GS_PARAM_HASH_VERSION pada ParamHashContract.mqh. |

### run_manifest.csv

**Jumlah kolom header: 17.** param_hash_version berada di kolom terakhir; urutan tabel mengikuti header aktual.

| # | Field | Representasi | Sumber dan format aktual |
|---:|---|---|---|
| 01 | run_id | string | g_gs_run_id yang sama dengan config snapshot pada instance EA tersebut. |
| 02 | schema_version | string | Macro GS_CSV_SCHEMA_G0, saat ini 1.1. |
| 03 | symbol | string | Argumen symbol; pemanggil EA mengirim _Symbol. |
| 04 | period | string | Argumen period; pemanggil EA mengirim EnumToString(_Period). |
| 05 | ea_version | string | cfg.ea_version; bersumber dari GS_EA_VERSION (1.1.0). |
| 06 | fractal_version | string | cfg.fractal_version; bersumber dari GS_FRACTAL_VERSION (PF-0.1.0). |
| 07 | param_hash | string | cfg.param_hash. |
| 08 | logic_hash | string | cfg.logic_hash. |
| 09 | constants_hash | string | cfg.constants_hash. |
| 10 | tester_model | string | InpTesterModel saat Strategy Tester; selain itu literal LIVE. |
| 11 | history_source | string | InpHistorySource, diteruskan sebagai argumen tanpa normalisasi di writer. |
| 12 | history_from | string | TimeToString(g_run_started_at, TIME_DATE|TIME_MINUTES); g_run_started_at diambil dari TimeCurrent() pada OnInit. |
| 13 | history_to | string | TimeToString(TimeCurrent(), TIME_DATE|TIME_MINUTES) pada OnDeinit. |
| 14 | history_quality_note | string | Pada pemanggil B0 saat ini literal NOT_ASSESSED_B0. |
| 15 | history_gap_count | integer | Literal -1 pada writer: sentinel bahwa gap belum dihitung; bukan jumlah gap yang terukur. |
| 16 | log_errors | integer | g_gs_log_errors saat manifest ditulis. Di writer saat ini counter bertambah ketika FileOpen gagal. |
| 17 | param_hash_version | string | Macro GS_PARAM_HASH_VER, bersumber dari GS_PARAM_HASH_VERSION pada ParamHashContract.mqh. |

### Aturan serialisasi yang benar-benar diterapkan

- Nama file aktual adalah config_snapshot_v1_1.csv dan run_manifest_v1_1.csv. Suffix berasal dari GS_CSV_SCHEMA_G0 (1.1 menjadi v1_1). File generik/legacy schema 1.0 tidak digunakan ulang sehingga row 1.1 tidak dapat ditambahkan di bawah header 1.0.
- Writer membuka file dengan FILE_READ | FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_COMMON dan delimiter titik koma. Sebelum append, writer membaca header file versi yang sama dan menolak file bila header berbeda; header baru hanya ditulis saat ukuran file nol.
- Header dan baris dikirim sebagai teks dengan terminator CRLF. Field string dinamis melewati GS_CsvEscapeField: field dengan delimiter, tanda kutip, CR, atau LF diapit tanda kutip; tanda kutip internal digandakan.
- Tidak ada token NULL khusus. String kosong, bila suatu sumber string kosong, menjadi field kosong. Field numerik tidak memiliki representasi NULL eksplisit. Satu-satunya sentinel numerik yang ditetapkan eksplisit pada G0 saat ini adalah history_gap_count = -1.
- history_from dan history_to hanya memiliki presisi tampilan tanggal dan menit. Kode tidak menambahkan offset atau label zona waktu. Keduanya adalah interval waktu yang diamati EA, bukan bukti kelengkapan rentang historis.
- account_trade_mode dan account_margin_mode disimpan sebagai kode integer enum MT5. Pemetaan ke label teks tidak dilakukan oleh writer.
- point dan tick_size menggunakan _Digits saat ini dalam DoubleToString, sedangkan tick_value menggunakan 2 digit. Jangan menafsirkan format ini sebagai presisi kanonik lintas simbol.
- `GS_CsvEnsureFolder` memeriksa hasil `FolderCreate`. Jika pembuatan gagal, pemeriksaan `FileIsExist` dan error 5018 membedakan direktori yang memang sudah ada dari kegagalan pembuatan folder.
- `GS_CsvWriteRow` memeriksa `FileOpen`, `FileSeek`, serta jumlah byte yang dikembalikan `FileWriteString` untuk header dan data. Short write atau operasi yang gagal menaikkan `log_errors`, mencatat peringatan, menutup handle yang terbuka, dan mengembalikan `false`.
- `FileFlush` pada MQL5 bertipe `void`, sehingga tidak memiliki nilai balik untuk diperiksa. Writer memanggil `FileFlush` lalu `FileClose`; keberadaan dan integritas hasil tetap harus diverifikasi dengan membaca CSV yang benar-benar dihasilkan.
- Kegagalan folder atau penulisan snapshot tidak menggagalkan `OnInit`. EA melanjutkan inisialisasi dalam keadaan telemetry degraded dan tetap mencoba menulis manifest pada `OnDeinit`; kegagalan tersebut tidak mengubah keputusan trading.
- GS_SafeToken hanya menormalkan run_id; perlindungan CSV untuk field string dilakukan oleh GS_CsvEscapeField.

### Batas cakupan dokumentasi ini

Daftar di atas mendeskripsikan dua header G0 yang sudah ada pada source revision yang diperiksa. Ini tidak menyatakan bahwa seluruh field normatif ADR-002 §7.2 sudah tersedia, tidak menetapkan skema untuk G1–G4, tidak mengubah aturan major/minor, serta tidak menyetujui format field baru. Field yang belum ditulis atau semantiknya belum dipastikan oleh source tidak boleh diasumsikan tersedia. Perubahan writer, escaping, nullable contract, timestamp/timezone, sentinel, atau versi skema harus melalui keputusan dan perubahan terpisah.

Pemeriksaan otomatis di tests/python/test_g0_csv_schema.py menjaga kesesuaian urutan header/dokumentasi, pemetaan ekspresi nilai, delimiter, escaping, header guard, pemeriksaan kegagalan operasi writer, dan lifecycle pasif. tools/csv_schema.py memvalidasi file G0 1.1 dan menolak header, versi, atau lebar row yang tidak kompatibel. Tes Python/static bukan bukti compile MetaEditor, runtime MetaTrader 5, atau keberhasilan flush/persistensi file pada Strategy Tester.
