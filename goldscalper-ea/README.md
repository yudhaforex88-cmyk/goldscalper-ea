# GoldScalper EA (MT5, XAUUSD)

EA scalping emas berbasis zona swing H1 dengan mode Bounce/Trend, skor M30, pola M5, basket maksimal 3 OP, satu SL bersama, serta telemetry CSV untuk evaluasi dan optimasi offline.

> **Status: SKELETON.** Source code belum mengimplementasikan spesifikasi perdagangan secara lengkap. Dokumen acuan: ADR-002 sumber; ringkasan penyelarasan repository ada di `docs/adr-002-alignment.md`. ADR-002 melengkapi dan mengklarifikasi ADR-001; alur dasar strategi tetap satu rangkaian Market -> Signal -> Risk -> Trade.

## G-22 parameter identity and G0 telemetry

Kontrak identitas parameter aktif adalah **GS-PARAM-HASH-V2**. Payload SHA-256 memuat tepat 11 optimized parameters dalam urutan kanonik; enam input bertipe double dan lima bertipe int. Skala tetap dan toleransi binary64 maksimum 1 ULP mengikuti ADR-002 §8.4 dan A07. Versi EA/fractal serta provenance tidak masuk ke param_hash.

G0 CSV memakai schema **1.1**. Kolom param_hash_version berada di posisi terakhir pada config_snapshot (32 kolom) dan run_manifest (17 kolom). File aktual bernama config_snapshot_v1_1.csv dan run_manifest_v1_1.csv; file schema lama tidak digunakan ulang. Validator Python tersedia di tools/csv_schema.py.

Lima file .set pada tests/fixtures/param_hash/ adalah golden test fixtures dengan asal-usul belum diverifikasi, bukan ekspor MT5 terverifikasi.

## Prinsip arsitektur

- `ZoneEngine` satu-satunya pemilik status zona; `ModeSwitch` satu-satunya pemilik mode.
- `SignalBuilder` menghasilkan keputusan sinyal beserta alasan, tetapi tidak mengirim order dan tidak menilai guard.
- Jalur buka/fill wajib melewati `RiskGate`; `OrderExecutor.Open` memvalidasi `GateDecision` dan `request_hash`.
- Jalur close/modify protektif tidak melewati RiskGate. Guard tidak boleh menghalangi exit atau perlindungan posisi.
- Logging pasif: tidak ikut mengambil keputusan dan kegagalan tulis tidak mengubah perdagangan.
- EA dan indikator mengeluarkan data/telemetry; pengolahan, penilaian, walk-forward, dan optimasi .set dilakukan oleh pipeline Python terpisah.

## Struktur

```
src/MQL5/                  Source MT5
  Experts/GoldScalper/       Orkestrasi EA
  Indicators/GoldScalper/    PivotFractal
  Include/GoldScalper/       Modul Config, Core, Account, Market,
                             Signal, Filters, Risk, Trade, Logging
docs/                      ADR, state machine, skema CSV, parameter, roadmap
data/news/                 CSV berita untuk Strategy Tester
presets/                   Kandidat/preset .set terkurasi
tools/                     Pipeline Python offline
tests/                     Skenario tester dan unit test Python
scripts/                   Integrasi repo dengan folder data MT5
```

## Alur data dan pengembangan

1. Backtest historis di MT5 Strategy Tester (dataset awal target 3-5 tahun, sesuai ketersediaan/kualitas data).
2. EA dan indikator merekam konteks pasar, pivot, zona, mode, skor, pola, sinyal diterima/ditolak, guard, risiko, basket, order, dan hasil.
3. CSV mentah menjadi input pipeline Python terpisah untuk validasi, join ID, pelabelan IS/OOS/holdout, dan evaluasi.
4. Hasil evaluasi dipakai untuk memilih parameter dan menghasilkan kandidat file `.set`.
5. Kandidat harus melalui walk-forward, holdout, dan forward test; hasil optimasi tidak otomatis siap live.

## Mulai

1. Hubungkan `src/MQL5` ke folder data terminal MT5 (lihat `scripts/`).
2. Buka `GoldScalper.mq5` di MetaEditor dan compile.
3. Jalankan Strategy Tester sesuai `tests/tester/README.md`.
4. Jalankan pipeline Python sesuai `tools/README.md`.

## Dokumen

- `docs/adr-002-alur-logika.md`: dokumen sumber ADR-002 lengkap (acuan implementasi).
- `docs/adr-002-alignment.md`: ringkasan penyelarasan repository terhadap ADR-002 sumber.
- `docs/param-hash.md`: panduan implementasi aktif GS-PARAM-HASH-V2; V1 hanya referensi historis/legacy. Kontrak normatif berada di ADR-002 §8.4 dan A07.
- `docs/architecture.md`: konteks ADR-001 dan klarifikasinya oleh ADR-002.
- `docs/state-machine.md`: ringkasan state machine.
- `docs/csv-schema.md`: kontrak data mentah dan skema CSV.
- `docs/parameters.md`: tingkat parameter, parameter terkunci, dan seleksi.
- `docs/roadmap.md`: batch B0-B8.
- `docs/open-items.md`: indeks keputusan G-01 sampai G-30 beserta status OPEN/APPROVED dan dependensinya.
- `docs/amendments/`: rekaman proposal dan keputusan. A07 untuk skala parameter/binary64 telah disetujui dan diinkorporasikan ke ADR-002 §8.4; materi proposal lain tetap non-normatif sampai disetujui dan diinkorporasikan.
- `docs/audit/independent-audit-handoff.md`: handoff audit historis untuk workstream/PR terdahulu; bukan prosedur aktif dua-chat.
- `docs/governance/`: tata kelola dan kebersihan repository.
- `docs/governance/project-roles-and-workflow.md`: pembagian tanggung jawab Project Owner, Build Chat, Audit Chat, MT5 Operator, dan Release Maintainer; satu-satunya sumber RACI.
- `docs/governance/build-audit-chat-operating-model.md`: prosedur kanonik dua-chat, batas read-only, format handoff, finding disposition, dan acceptance.
- `docs/governance/document-control-and-source-of-truth.md`: hierarki sumber kebenaran, kepemilikan dokumen, dan aturan sinkronisasi.
- `docs/audit/remediation-register-2026-12-20.md`: snapshot status tindak lanjut per 45 temuan audit independen pada 20 Desember 2026.
- `docs/ADR-CODING-REMEDIATION-B0.md`: ADR remediation B0 yang disetujui, termasuk work packages, hold points, dan acceptance gates.
- `docs/coding/ADR-CODING-B0.md`: spesifikasi coding B0 berstatus Proposed; bukan sumber aturan strategi atau bukti implementasi.
- `docs/audit/evidence/`: catatan evidence compile, parity, CI, dan repository hygiene dengan identitas commit serta batas validasinya.

## Peran, Audit, dan Validasi

- **Project Owner** memegang keputusan strategi, risk acceptance, acceptance proyek, validasi MT5, merge, dan release.
- **Build Chat** mengoordinasikan arsitektur, spesifikasi, coding plan, implementasi, test, dokumentasi, PR, dan remediasi.
- **Audit Chat** melakukan internal technical review secara read-only terhadap exact Base SHA dan Head SHA. Audit Chat tidak mengubah repository atau memutuskan strategi.
- Pemisahan dua chat adalah pemisahan konteks/proses, bukan audit eksternal atau jaminan independensi pihak ketiga. Audit eksternal bersifat opsional kecuali diwajibkan oleh kebijakan repository atau keputusan Owner.
- Modul `SKELETON` dinilai berdasarkan ruang lingkup batch yang disepakati; status tersebut tidak otomatis menjadi kegagalan review.
- Hasil compile MT5 hanya dinyatakan terverifikasi jika tersedia bukti MetaEditor. Pemeriksaan statis, CI, atau tes Python bukan pengganti compile/runtime MT5.

Lihat [Build–Audit Chat Operating Model](docs/governance/build-audit-chat-operating-model.md) dan [Project Roles and Workflow](docs/governance/project-roles-and-workflow.md) untuk ketentuan lengkap.

Matriks RACI hanya memiliki satu sumber kanonik di `docs/governance/project-roles-and-workflow.md` §3. Dokumen governance lain dan CONTRIBUTING harus menautkan matriks tersebut, bukan menyalinnya.
