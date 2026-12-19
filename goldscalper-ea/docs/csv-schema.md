> **Status: RINGKASAN TURUNAN — BUKAN SUMBER NORMATIF TERPISAH.** ADR-002 adalah satu-satunya sumber normatif. Amandemen A01–A06 saat ini DRAFT/PROPOSED dan belum berlaku sampai disetujui serta diincorporate ke ADR-002. Jika ringkasan ini berbeda atau tertinggal, ikuti ADR-002 dan jangan mulai implementasi dari proposal yang belum disetujui.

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