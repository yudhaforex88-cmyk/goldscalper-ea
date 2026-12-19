# GoldScalper EA (MT5, XAUUSD)

EA scalping emas berbasis zona swing H1 dengan mode Bounce/Trend, skor M30, pola M5, basket maksimal 3 OP, satu SL bersama, serta telemetry CSV untuk evaluasi dan optimasi offline.

> **Status: SKELETON.** Source code belum mengimplementasikan spesifikasi perdagangan secara lengkap. Dokumen acuan: ADR-002 sumber; ringkasan penyelarasan repository ada di `docs/adr-002-alignment.md`. ADR-002 melengkapi dan mengklarifikasi ADR-001; alur dasar strategi tetap satu rangkaian Market -> Signal -> Risk -> Trade.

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
- `docs/param-hash.md`: kontrak kanonik SHA-256 B0.
- `docs/architecture.md`: konteks ADR-001 dan klarifikasinya oleh ADR-002.
- `docs/state-machine.md`: ringkasan state machine.
- `docs/csv-schema.md`: kontrak data mentah dan skema CSV.
- `docs/parameters.md`: tingkat parameter, parameter terkunci, dan seleksi.
- `docs/roadmap.md`: batch B0-B8.
- `docs/open-items.md`: indeks keputusan G-01 sampai G-30 yang masih OPEN.
- `docs/amendments/`: proposal A01-A06; belum normatif sampai diincorporate ke ADR-002.
- `docs/audit/independent-audit-handoff.md`: ruang lingkup audit independen.
- `docs/governance/`: tata kelola dan kebersihan repository.
- `docs/governance/project-roles-and-workflow.md`: pembagian tanggung jawab Project Owner, ChatGPT, tim audit independen, serta alur persetujuan dan validasi.
- `docs/audit/remediation-register-2026-12-20.md`: status tindak lanjut per 45 temuan audit independen.

## Peran, Audit, dan Validasi

- **Project Owner** memegang keputusan akhir, menyetujui ADR/coding plan, dan melakukan compile serta validasi langsung melalui MetaEditor MT5.
- **ChatGPT** mengoordinasikan ADR, spesifikasi, coding plan, dan analisis temuan audit; tidak mengubah keputusan terkunci tanpa persetujuan.
- **Independent Audit Team** memeriksa kesesuaian terhadap baseline dan ADR, menjalankan pengujian yang tersedia, serta melaporkan temuan dengan bukti. Auditor tidak mengubah arah proyek atau aturan strategi.
- Modul `SKELETON` dinilai berdasarkan ruang lingkup B0 yang disepakati; status tersebut tidak otomatis menjadi kegagalan audit.
- Hasil compile MT5 hanya dinyatakan terverifikasi jika tersedia bukti dari MetaEditor. Pemeriksaan statis atau tes Python bukan pengganti compile/runtime MT5.

Lihat [Project Roles and Workflow](docs/governance/project-roles-and-workflow.md) untuk ketentuan lengkap.
