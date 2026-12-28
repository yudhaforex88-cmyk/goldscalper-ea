> **Status: RINGKASAN TURUNAN — BUKAN SUMBER NORMATIF TERPISAH.** ADR-002 adalah satu-satunya sumber normatif. G-14 telah disetujui dan diinkorporasikan ke ADR-002 §5.3. G-22 identity hierarchy, skala parameter, serta aturan binary64 maksimum 1 ULP telah disetujui dan diinkorporasikan ke ADR-002 §8.4 melalui A05/A07. A01–A04 dan A06 tetap DRAFT/PROPOSED untuk bagian yang belum disetujui/diinkorporasikan. Prasyarat batch harus mengikuti decision register dan ADR-002 terkini.

# Roadmap Pembangunan — ADR-002 §9

Satu branch dan satu issue per batch. Batch berikutnya dimulai setelah kriteria selesai batch sebelumnya terpenuhi. Perubahan kontrak batch yang sudah selesai hanya melalui amandemen ADR-002.

| Batch | Lingkup | Output CSV | Kriteria selesai |
|---|---|---|---|
| B0 Fondasi | Types, Config, Utils, kerangka Clock, CsvWriter, config_snapshot/run_manifest, include mandiri, lint dependensi, CI compile/lint/pytest, rapikan struktur dan satu sumber VERSION | G0 | compile bersih; lint lolos; param_hash MQL5 = Python untuk 5 contoh .set |
| B1 Akun dan waktu | AccountProfile, Clock GMT/DST/rollover/Jumat | - | skenario 6 dan 8; unit test DST |
| B2 Pivot | PivotFractal, PivotReader, kontrak buffer dan embedding indikator | - | grafik dan tester identik tanpa repaint; label HH/HL/LH/LL benar |
| B3 Zona dan mode | ZoneEngine, ModeSwitch | G1 zones | skenario 1; transisi hanya maju; zone_id konsisten |
| B4 Sinyal | ScoreM30, StructureM5, PatternM5, SignalBuilder, mode SIGNAL_ONLY | G2 signals | skenario 9; semua reject memiliki alasan; distribusi alasan dapat dievaluasi |
| B5 Filter dan risiko | Session/Spread/NewsFilter, EquityGuard, LotCalculator, RiskGate | G4 equity_log | matriks guard dan skenario terkait lulus |
| B6 Eksekusi | OrderExecutor, BasketManager, ExitManager | G3 baskets/orders | skenario 1-10 lulus; tidak ada pelanggaran invariant |
| B7 Pipeline Python | ingest, validasi schema, join ID, split IS/OOS/holdout, walk-forward, make_set | konsumsi G0-G4 | pytest nyata; schema major asing ditolak |
| B8 Optimasi dan forward | T1a -> T1b -> T2 -> T3, uji gabungan, demo forward 4 minggu, uji lot minimum | laporan seleksi + kandidat .set | kriteria ADR-002 §8 lolos pada OOS/holdout |

## Prioritas eksekusi Owner — local-first (2026-12-28)

Fokus tahap awal adalah membuat EA dapat diuji di PC Windows yang tersedia, memverifikasi telemetry CSV, lalu menganalisis hasil dan menyiapkan kandidat `.set` secara offline dengan Python lokal.

Urutan kerja ringkas:
1. Audit baseline source, parameter, CSV, tes, dan integrasi MT5.
2. Selesaikan minimum runnable EA tanpa mengarang aturan strategi.
3. Jalankan smoke test lokal di MetaEditor/MT5 Strategy Tester.
4. Validasi CSV yang benar-benar dihasilkan terhadap schema 1.1 dan GS-PARAM-HASH-V2.
5. Analisis CSV dan siapkan kandidat `.set` hanya dalam ruang parameter yang sudah diizinkan.
6. Retest kandidat di MT5 dan simpan provenance.

Server khusus, Debian/OCI, timezone generator, dan production Trusted UTC provider ditunda dari prioritas awal. Penundaan tidak membatalkan keputusan yang telah disetujui dan tidak mengizinkan penggantian aturan UTC/session dengan asumsi atau jam tetap. Ketergantungan yang menghalangi pengujian harus dilaporkan untuk keputusan Owner.

Setiap paket perubahan memerlukan persetujuan eksplisit Owner melalui chat sebelum implementasi. Prioritas ini tidak mengubah urutan/prasyarat normatif batch B0-B8, keputusan strategi OPEN, parameter, atau kontrak CSV.

## Ketentuan dataset

- Dataset awal CSV berasal dari backtest MT5 Strategy Tester target 3-5 tahun; periode aktual, kualitas data, dan gap wajib masuk manifest.
- EA dan PivotFractal merekam parameter serta telemetry yang dibutuhkan untuk penilaian, termasuk sinyal ditolak.
- Pengolahan CSV dan optimasi .set dikerjakan pipeline Python terpisah, bukan di dalam EA.
- B0 memasang fondasi pencatatan; dataset historis skala penuh dijalankan setelah jalur telemetry yang relevan tersedia.

## Ketentuan implementasi

- Modul batch yang belum dibangun memakai stub netral agar EA tetap dapat dikompilasi.
- Setiap batch menambah test script di `MQL5/Scripts/GoldScalper/Tests` dan pemetaan di `tests/scenarios.md`.
- Jangan mengubah logika strategi saat penyelarasan dokumentasi ini. Implementasi mengikuti spesifikasi setelah dokumen disepakati.