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

## Alur kerja tahap awal — local-first

**Arah Owner (2026-12-28):** fokus pertama adalah membuat EA dapat di-compile dan diuji secara lokal, menghasilkan CSV yang dapat diperiksa, lalu menggunakan hasil CSV untuk mengevaluasi dan menyiapkan kandidat parameter `.set`. Infrastruktur server, Debian, OCI, dan generator timezone terpisah bukan prasyarat tahap awal.

Alur kerja praktis:

1. Verifikasi kondisi source, parameter, CSV writer/schema, dan integrasi MT5 pada exact commit.
2. Selesaikan hambatan minimum agar EA dapat di-compile di MetaEditor dan menjalankan smoke test di MT5 Strategy Tester. Status ini hanya membuktikan runnable/test harness, bukan strategi selesai.
3. Verifikasi telemetry CSV yang benar-benar dihasilkan EA. Pertahankan kontrak G0 schema 1.1 dan GS-PARAM-HASH-V2; perubahan schema/hash bukan bagian dari pekerjaan rutin.
4. Gunakan Python lokal untuk membaca, memvalidasi, menggabungkan, dan menganalisis CSV. Kandidat `.set` hanya menggunakan parameter yang memang diizinkan oleh keputusan dan kontrak saat ini.
5. Uji ulang setiap kandidat `.set` di MT5 Strategy Tester dan simpan provenance hasilnya. Hasil eksplorasi tidak otomatis menjadi kandidat final atau izin live.

**Kontrol perubahan:** setiap paket perubahan—termasuk bug fix, refactor, test, dokumentasi, parameter, atau CSV—harus diajukan lebih dahulu oleh Build Chat dan memperoleh persetujuan eksplisit Owner melalui chat sebelum implementasi. Persetujuan hanya berlaku untuk scope yang dijelaskan. Perluasan scope atau perubahan berikutnya harus dimintakan persetujuan lagi. Tidak ada implementasi atau merge otomatis.

**Batas penting:** jangan mengubah aturan strategi, default/range/step parameter, hash contract, atau arti/schema CSV tanpa keputusan Owner yang sesuai. Keputusan B1 tentang UTC, broker/session, dan risk tetap berlaku; penundaan infrastruktur hanya menunda pelaksanaannya, bukan membatalkan atau mengganti aturannya. Jika ketentuan yang disetujui menghalangi test lokal, catat blocker dan minta keputusan Owner—jangan menggantinya diam-diam dengan waktu server, jam tetap, atau asumsi lain.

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
- `docs/roadmap.md`: ringkasan batch B0-B8 dan prioritas local-first.
- `docs/coding/implementation-roadmap.md`: urutan implementasi dan tahap runnable EA → CSV → optimasi lokal.
- `docs/evaluation/csv-evaluation-protocol.md`: aturan evaluasi CSV dan batas seleksi kandidat.
- `docs/open-items.md`: indeks keputusan G-01 sampai G-30 beserta status OPEN/APPROVED dan dependensinya.
- `docs/amendments/`: rekaman proposal dan keputusan. A07 untuk skala parameter/binary64 telah disetujui dan diinkorporasikan ke ADR-002 §8.4; materi proposal lain tetap non-normatif sampai disetujui dan diinkorporasikan.
- `docs/audit/independent-audit-handoff.md`: ruang lingkup audit independen.
- `docs/governance/`: tata kelola dan kebersihan repository.
- `docs/governance/project-roles-and-workflow.md`: pembagian tanggung jawab Project Owner, ChatGPT, tim audit independen, serta alur persetujuan dan validasi.
- `docs/governance/document-control-and-source-of-truth.md`: hierarki sumber kebenaran, kepemilikan dokumen, dan aturan sinkronisasi.
- `docs/audit/remediation-register-2026-12-20.md`: snapshot status tindak lanjut per 45 temuan audit independen pada 20 Desember 2026.
- `docs/ADR-CODING-REMEDIATION-B0.md`: ADR remediation B0 yang disetujui, termasuk work packages, hold points, dan acceptance gates.
- `docs/coding/ADR-CODING-B0.md`: spesifikasi coding B0 berstatus Proposed; bukan sumber aturan strategi atau bukti implementasi.
- `docs/audit/evidence/`: catatan evidence compile, parity, CI, dan repository hygiene dengan identitas commit serta batas validasinya.

## Peran, Audit, dan Validasi

- **Project Owner** memegang keputusan akhir dan memberikan persetujuan eksplisit melalui chat sebelum setiap paket perubahan; Owner juga melakukan/menyetujui validasi MT5, acceptance, dan merge secara terpisah.
- **Build Chat** menyiapkan proposal perubahan, mengimplementasikan hanya scope yang disetujui, menjalankan tes yang tersedia, dan menyinkronkan dokumentasi terkait.
- **Audit Chat** melakukan technical audit internal pada exact SHA dan menerbitkan laporan audit append-only; Audit Chat tidak mengubah source, strategi, atau keputusan Owner.
- Modul `SKELETON` dinilai berdasarkan ruang lingkup B0 yang disepakati; status tersebut tidak otomatis menjadi kegagalan audit.
- Hasil compile MT5 hanya dinyatakan terverifikasi jika tersedia bukti dari MetaEditor. Pemeriksaan statis atau tes Python bukan pengganti compile/runtime MT5.

Lihat [Project Roles and Workflow](docs/governance/project-roles-and-workflow.md) untuk alur persetujuan, pembagian Build/Audit Chat, dan batas validasi.

Matriks RACI hanya memiliki satu sumber kanonik di `docs/governance/project-roles-and-workflow.md` §3. Dokumen governance lain dan CONTRIBUTING harus menautkan matriks tersebut, bukan menyalinnya.
