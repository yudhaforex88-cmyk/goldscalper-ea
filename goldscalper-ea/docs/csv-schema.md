# Skema CSV v1.0

Semua file memuat `schema_version`, `run_id`, `param_hash`. Kunci relasi:
`zone_id -> signal_id -> basket_id -> ticket`. Live dan tester ditulis ke folder berbeda
(`Files/GoldScalper/live/` dan `.../tester/`). Flush saat basket selesai.

| File | Isi | Kolom utama |
|---|---|---|
| config_snapshot | 1 baris per sesi | versi EA, param_hash, semua input, jenis akun, mode, simbol, broker, leverage, waktu mulai |
| zones | 1 per zona | zone_id, tipe, batas atas/bawah, ATR saat dibuat, fractal_label, swing_amplitude_atr, zone_touch_count, bars_to_break, waktu tembus, status akhir, waktu lock |
| signals | 1 per sinyal, termasuk yang ditolak | signal_id, zone_id, mode, score_profile, skor + 4 komponen, pola M5, spread, ATR M5, jam/sesi, menit ke news, structure_id_op2/op3, dist_op1_op2_atr, dist_op3_to_sl_d, RR OP1, keputusan, alasan penolakan |
| baskets | 1 per basket | basket_id, signal_id, mode, arah, SL awal, ops_filled_count, be_trigger_type, waktu BE, tolerance_used, mae_r, mfe_r, news_tighten_applied, daily_lock_applied, hasil R dan uang, durasi |
| orders | 1 per OP | ticket, basket_id, indeks OP, lot, risk_target_pct, risk_realized_pct, margin_used_pct, fill_reason, harga open, TP, harga close, alasan close, komisi, swap, slippage, profit |
| equity_log | harian | tanggal, equity awal/akhir, DD dari puncak, pengali risiko, risiko terpakai, jumlah basket, status DAILY_LOCK |

Perubahan kolom wajib menaikkan `schema_version` dan memperbarui `tools/ingest.py`.
