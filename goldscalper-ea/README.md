# GoldScalper EA (MT5, XAUUSD)

> **Status: SKELETON.** Source code belum mengimplementasikan spesifikasi perdagangan secara lengkap. G-22 hanya memigrasikan identitas 11 parameter optimisasi ke GS-PARAM-HASH-V2; ini bukan implementasi strategi dan bukan bukti siap backtest, demo, atau live.

## G-22 parameter identity

Kontrak aktif adalah **GS-PARAM-HASH-V2**. Payload SHA-256 memuat tepat 11 optimized parameters dalam urutan kanonik, memakai skala tetap per parameter dan toleransi representasi binary64 maksimum 1 ULP. `docs/param-hash.md` adalah panduan implementasi turunan; aturan normatif berada di ADR-002 §8.4 dan A07. Kedua output CSV mencatat `param_hash_version`; skema G0 adalah 1.1.

Enam dari sebelas optimized inputs bertipe `double`; lima lainnya bertipe `int`. Lima fixture `.set` pada `tests/fixtures/param_hash/` adalah golden test fixtures dengan asal-usul belum diverifikasi, bukan ekspor MT5 terverifikasi.

## Prinsip dan alur

EA mempertahankan pemisahan Market → Signal → Risk → Trade. Logging bersifat pasif. Evaluasi dan optimasi `.set` dilakukan oleh pipeline Python terpisah. Hasil kandidat tetap harus melewati Strategy Tester, walk-forward, holdout, dan forward test sesuai acceptance yang berlaku.

## Mulai

1. Hubungkan `src/MQL5` ke folder data terminal MT5 (lihat `scripts/`).
2. Buka `GoldScalper.mq5` di MetaEditor dan compile.
3. Jalankan Strategy Tester sesuai `tests/tester/README.md`.
4. Jalankan pipeline Python sesuai `tools/README.md`.

## Dokumen otoritatif dan tata kelola

- [ADR-002 — aturan strategi/arsitektur normatif](docs/adr-002-alur-logika.md).
- [Strategy Decision Register — status G-01..G-30](docs/decisions/strategy-decision-register.md).
- [Parameter Inventory — baseline parameter](docs/parameter-inventory.md).
- [Parameter Inventory Status Addendum — status pasca-A07](docs/amendments/parameter-inventory-status-2026-12-22.md).
- [A07 — skala parameter dan aturan binary64](docs/amendments/ADR-002-A07-parameter-scale-and-ULP.md).
- [Document Control — sumber kebenaran, pemilik dokumen, dan sinkronisasi](docs/governance/document-control-and-source-of-truth.md).
- [Project Roles and Workflow — tanggung jawab dan approval boundary](docs/governance/project-roles-and-workflow.md).
- [CONTRIBUTING — checklist branch/PR dan sinkronisasi](CONTRIBUTING.md).
- [Implementation Roadmap](docs/coding/implementation-roadmap.md).
- [CSV schema](docs/csv-schema.md).
- [G-22 implementation guide](docs/param-hash.md) dan [audit/evidence index](docs/audit/).

README ini hanya overview dan index. Bila ringkasan berbeda dari dokumen otoritatif, ikuti sumber otoritatif dan ajukan koreksi summary dalam PR yang sama. Status audit/evidence selalu terikat exact commit SHA dan tidak disimpulkan dari teks README.
