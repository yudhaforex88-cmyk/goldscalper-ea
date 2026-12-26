> **Status: RINGKASAN TURUNAN — BUKAN SUMBER NORMATIF TERPISAH.** ADR-002 adalah satu-satunya sumber normatif. G-14 telah disetujui dan diinkorporasikan ke ADR-002 §5.3; G-22 ke §8.4 melalui A05/A07; ARCH-01 lintas-broker ke §3.4 melalui A08. G-02, G-06 dan G-21 telah disetujui/diinkorporasikan melalui A09/A10 dan diperbarui melalui A11 (weekly-break, weekday session, DAILY_LOCK UNKNOWN, spread USD/oz normalization). Status keputusan lain mengikuti register.

# Roadmap Pembangunan — ADR-002 §9

Satu branch dan satu issue per batch. Batch berikutnya dimulai setelah kriteria selesai batch sebelumnya terpenuhi. Perubahan kontrak batch yang sudah selesai hanya melalui amandemen ADR-002.

| Batch | Lingkup | Output CSV | Kriteria selesai |
|---|---|---|---|
| B0 Fondasi | Types, Config, Utils, kerangka Clock, CsvWriter, config_snapshot/run_manifest, include mandiri, lint dependensi, CI compile/lint/pytest, rapikan struktur dan satu sumber VERSION | G0 | compile bersih; lint lolos; param_hash MQL5 = Python untuk 5 contoh .set |
| B1 Akun dan waktu | AccountProfile, Clock UTC/DST/weekly-break/holiday sessions | - | minimal dua profil broker tervalidasi; DST replay; Jumat close, Jumat CLOSED, early close Kamis, continuous-symbol policy UNKNOWN; weekday session; UTC day boundary; alias simbol dan deterministic replay |
| B2 Pivot | PivotFractal, PivotReader, kontrak buffer dan embedding indikator | - | grafik dan tester identik tanpa repaint; label HH/HL/LH/LL benar |
| B3 Zona dan mode | ZoneEngine, ModeSwitch | G1 zones | skenario 1; transisi hanya maju; zone_id konsisten |
| B4 Sinyal | ScoreM30, StructureM5, PatternM5, SignalBuilder, mode SIGNAL_ONLY | G2 signals | skenario 9; semua reject memiliki alasan; distribusi alasan dapat dievaluasi |
| B5 Filter dan risiko | Session/Spread/NewsFilter, EquityGuard, LotCalculator, RiskGate | G4 equity_log | matriks guard dan skenario terkait lulus |
| B6 Eksekusi | OrderExecutor, BasketManager, ExitManager | G3 baskets/orders | skenario 1-10 lulus; tidak ada pelanggaran invariant |
| B7 Pipeline Python | ingest, validasi schema, join ID, split IS/OOS/holdout, walk-forward, make_set | konsumsi G0-G4 | pytest nyata; schema major asing ditolak |
| B8 Optimasi dan forward | T1a -> T1b -> T2 -> T3, uji gabungan, demo forward 4 minggu, uji lot minimum | laporan seleksi + kandidat .set | kriteria ADR-002 §8 lolos pada OOS/holdout |

## Ketentuan dataset

- Dataset awal CSV berasal dari backtest MT5 Strategy Tester target 3-5 tahun; periode aktual, kualitas data, dan gap wajib masuk manifest.
- EA dan PivotFractal merekam parameter serta telemetry yang dibutuhkan untuk penilaian, termasuk sinyal ditolak.
- Pengolahan CSV dan optimasi .set dikerjakan pipeline Python terpisah, bukan di dalam EA.
- B0 memasang fondasi pencatatan; dataset historis skala penuh dijalankan setelah jalur telemetry yang relevan tersedia.

## Ketentuan implementasi

- Modul batch yang belum dibangun memakai stub netral agar EA tetap dapat dikompilasi.
- Setiap batch menambah test script di `MQL5/Scripts/GoldScalper/Tests` dan pemetaan di `tests/scenarios.md`.
- Jangan mengubah logika strategi saat penyelarasan dokumentasi ini. Implementasi mengikuti spesifikasi setelah dokumen disepakati.