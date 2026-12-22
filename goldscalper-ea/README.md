# GoldScalper EA (MT5, XAUUSD)

> **Status: SKELETON.** Source code belum mengimplementasikan spesifikasi perdagangan secara lengkap. G-22 hanya memigrasikan identitas 11 parameter optimisasi ke GS-PARAM-HASH-V2; ini bukan implementasi strategi dan bukan bukti siap backtest, demo, atau live.

## G-22 parameter identity

Kontrak aktif adalah **GS-PARAM-HASH-V2**. Payload SHA-256 memuat tepat 11 optimized parameters dalam urutan kanonik, memakai skala tetap per parameter dan toleransi representasi binary64 maksimum 1 ULP. `docs/param-hash.md` merupakan catatan historis V1, bukan kontrak implementasi aktif. Kedua output CSV mencatat `param_hash_version`; skema G0 meningkat menjadi 1.1.

Lima file `.set` pada `tests/fixtures/param_hash/` adalah golden test fixtures dengan asal-usul belum diverifikasi, bukan ekspor MT5 terverifikasi.

## Prinsip dan alur

EA mempertahankan pemisahan Market -> Signal -> Risk -> Trade. Logging bersifat pasif. Evaluasi dan optimasi `.set` dilakukan oleh pipeline Python terpisah. Hasil kandidat tetap harus melewati Strategy Tester, walk-forward, holdout, dan forward test sesuai acceptance yang berlaku.

## Mulai

1. Hubungkan `src/MQL5` ke folder data terminal MT5 (lihat `scripts/`).
2. Buka `GoldScalper.mq5` di MetaEditor dan compile.
3. Jalankan Strategy Tester sesuai `tests/tester/README.md`.
4. Jalankan pipeline Python sesuai `tools/README.md`.

## Dokumen penting

- `docs/adr-002-alur-logika.md`: ADR strategi dan arsitektur.
- `docs/amendments/ADR-002-A07-parameter-scale-and-ULP.md`: keputusan skala dan aturan binary64.
- `docs/param-hash.md`: catatan historis GS-PARAM-HASH-V1.
- `docs/audit/evidence/`: evidence dengan identitas source/build dan batas validasinya.
