# Panduan Kontribusi

## 1. Sumber kebenaran dan otoritas

- [ADR-002](docs/adr-002-alur-logika.md) adalah satu-satunya sumber normatif untuk aturan strategi dan arsitektur yang disetujui.
- [Document Control and Source of Truth](docs/governance/document-control-and-source-of-truth.md) menentukan pemilik dokumen, pihak yang berwenang menyetujui, dan dokumen turunan yang harus disinkronkan.
- [Project Roles and Workflow](docs/governance/project-roles-and-workflow.md) menetapkan siapa yang menyusun, mengimplementasikan, mengaudit, memvalidasi MT5, dan melakukan merge.
- [Strategy Decision Register](docs/decisions/strategy-decision-register.md) adalah sumber status G-01..G-30. [open-items.md](docs/open-items.md) hanya indeks ringkas.
- Amandemen berstatus DRAFT/PROPOSED belum mengubah aturan. APPROVED belum sama dengan INCORPORATED.
- Rekomendasi auditor bukan persetujuan Owner dan tidak boleh langsung menjadi aturan atau implementasi.
- Source code menunjukkan perilaku implementasi aktual, bukan persetujuan terhadap keputusan strategi yang belum disetujui.

## 2. Pembagian tanggung jawab

- **Project/Strategy Owner:** menyetujui keputusan strategi, parameter, schema semantics, scope, acceptance, merge, dan release.
- **Architecture & Documentation Coordinator:** menyiapkan ADR/plan, menjaga document map/register/index dan sinkronisasi antarfile. Tidak menyetujui keputusan strategi.
- **Implementation Author:** mengubah source, tes, dan dokumen implementasi sesuai ADR/plan yang disetujui.
- **Independent Audit Team:** mengaudit exact commit SHA secara terpisah; tidak mengubah source atau keputusan normatif dalam peran auditor.
- **MT5 Validation Operator:** menjalankan MetaEditor/MT5 dan mengumpulkan evidence; saat ini peran ini dijalankan Owner kecuali didelegasikan.
- **Release Maintainer:** memeriksa gate dan melakukan merge/tag; saat ini Project Owner.

Penulis perubahan tidak boleh menjadi satu-satunya auditor independen untuk perubahan yang sama.

## 3. Cabang dan PR

- `main`: cabang stabil; perubahan melalui pull request dan acceptance gates.
- `build/<batch>-<scope>`: implementasi satu batch, contoh `build/b0-foundation`.
- `docs/<scope>`: perubahan dokumentasi/governance tanpa perubahan strategi/runtime.
- `fix/<scope>`: perbaikan teknis terisolasi yang tidak mengubah keputusan strategi.
- Satu branch dan satu issue per batch atau paket perubahan yang dapat diaudit.
- PR harus mengidentifikasi base SHA, head SHA, scope, acceptance criteria, daftar dokumen terdampak, hasil tes, evidence, dan item yang masih OPEN.
- Branch yang mergeable secara teknis belum berarti telah diterima atau boleh di-merge.

## 4. Urutan perubahan normatif

1. Identifikasi sumber otoritatif dan semua dokumen yang terkena dampak.
2. Jika perubahan menyentuh aturan strategi, formula, nilai/range/step parameter, membership hash, atau arti CSV schema, ajukan keputusan/amendment kepada Owner terlebih dahulu.
3. Catat keputusan exact text, Owner, tanggal, alasan, bukti, dan referensi ADR.
4. Masukkan teks yang disetujui ke ADR-002 dan riwayat amandemen sebelum menganggapnya INCORPORATED.
5. Implementasikan source dan regression tests sesuai coding plan.
6. Sinkronkan dokumen turunan dan index yang relevan pada PR yang sama.
7. Jalankan CI dan tes lokal; lakukan MetaEditor/MT5 bila gate memerlukannya.
8. Minta audit independen pada exact HEAD setelah source/evidence siap.

Jangan mengisi keputusan OPEN dengan default yang disimpulkan dari kode, fixture, dokumen lama, atau saran auditor.

## 5. Checklist wajib sebelum PR siap

- [ ] Sumber normatif/otoritatif dan exact base/head SHA dicantumkan.
- [ ] Perubahan keputusan yang memerlukan Owner approval telah disetujui dan direkam; tidak ada status OPEN yang diisi diam-diam.
- [ ] ADR/amendment, decision register, parameter inventory, coding plan, CSV schema, atau hash contract diperbarui sesuai change-impact matrix.
- [ ] Summary/index seperti README, open-items, architecture, state-machine, parameters, roadmap, dan param-hash disinkronkan bila terkena dampak; bila tidak, alasan pengecualian ditulis.
- [ ] Tidak ada duplicate numbered section, broken local Markdown link, atau dokumen turunan yang mengklaim menjadi sumber normatif.
- [ ] Tests/CI dijalankan terhadap exact HEAD; output dan jumlah pass/fail dicatat.
- [ ] MetaEditor compile, MT5 parity, Strategy Tester, dan CI dipisahkan sebagai jenis evidence yang berbeda.
- [ ] Evidence MT5 menyertakan source/commit hash, MetaEditor/terminal build, file/input yang diuji, logs, dan batasan.
- [ ] Audit report/evidence lama tidak diedit atau dihapus; audit baru/addendum memakai path baru.
- [ ] Independent Audit Team meninjau exact HEAD dan mencatat temuan beserta bukti.
- [ ] PR body menyatakan gate yang belum PASS/NOT VERIFIED; tidak ada klaim merge-ready bila mandatory gate masih terbuka.

## 6. Aturan commit dan dokumentasi

Format commit: `<type>(<scope>): <summary>`.

Tipe: `feat`, `fix`, `refactor`, `docs`, `test`, `chore`.

Contoh:
- `docs(governance): define document ownership and source of truth`
- `fix(csv-writer): handle initialization failure`

Perubahan switch mode, risk, execution, hash identity, parameter contract, atau CSV semantics wajib memperbarui dokumen normatif dan migration/test plan dalam paket perubahan yang sama.

## 7. Test dan evidence boundary

CI, Python tests, source lint, MetaEditor compile, MT5 runtime parity, Strategy Tester, independent review, dan Owner acceptance adalah gate berbeda.

- CI hijau tidak membuktikan MetaEditor compile atau MT5 runtime.
- Python parity tidak membuktikan MQL5 parity tanpa menjalankan harness MT5.
- Dokumen/spec yang lengkap tidak membuktikan implementasi.
- Evidence dari commit lama tidak berlaku otomatis untuk HEAD baru.
- Hasil yang tidak dijalankan harus ditulis sebagai NOT VERIFIED, bukan PASS.

## 8. Audit history dan repository hygiene

- File di `docs/audit/evidence/` dan laporan audit bertanggal adalah rekaman historis append-only.
- Koreksi dibuat sebagai addendum/correction note baru yang merujuk ke file lama dan hash-nya.
- Jangan menghapus ZIP, arsip, folder duplikat, fixture, atau source lama sebelum inventory, hash, dan keputusan Owner tersedia.
- Dated remediation registers/WP notes adalah snapshot historis; status terkini harus merujuk register/PR terbaru dan exact SHA.

## 9. Rilis

Tag rilis menggunakan `vX.Y.Z`. Perbarui VERSION dan CHANGELOG sesuai version contract yang berlaku. Simpan preset .set terpilih dengan nama yang mengandung versi dan param_hash hanya setelah kandidat lolos protokol seleksi serta forward validation. Merge/tag tidak boleh dianggap sebagai bukti EA siap live tanpa seluruh gate strategi dan risiko.
