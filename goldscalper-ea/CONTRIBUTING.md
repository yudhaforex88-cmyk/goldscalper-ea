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

Gunakan [Project Roles and Workflow](docs/governance/project-roles-and-workflow.md) sebagai satu-satunya sumber definisi peran dan matriks RACI. [Document Control and Source of Truth](docs/governance/document-control-and-source-of-truth.md) menetapkan otoritas dokumen dan change-impact matrix. File CONTRIBUTING ini hanya menerjemahkan aturan tersebut menjadi langkah kerja; tidak mengulang daftar peran atau tabel RACI.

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
8. Minta ChatGPT Audit Chat melakukan technical audit pada exact HEAD setelah source/evidence siap; ikuti GOV-01 Revised.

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
- [ ] ChatGPT Audit Chat meninjau exact HEAD dan mencatat temuan beserta bukti; hasilnya bukan GitHub human approval.
- [ ] PR body menyatakan gate yang belum PASS/NOT VERIFIED; tidak ada klaim merge-ready bila mandatory gate masih terbuka.

## 6. Aturan commit dan dokumentasi

Format commit: `<type>(<scope>): <summary>`.

Tipe: `feat`, `fix`, `refactor`, `docs`, `test`, `chore`.

Contoh:
- `docs(governance): define document ownership and source of truth`
- `fix(csv-writer): handle initialization failure`

Perubahan switch mode, risk, execution, hash identity, parameter contract, atau CSV semantics wajib memperbarui dokumen normatif dan migration/test plan dalam paket perubahan yang sama.

## 7. Test dan evidence boundary

CI, Python tests, source lint, MetaEditor compile, MT5 runtime parity, Strategy Tester, ChatGPT technical audit, dan Owner acceptance adalah jenis bukti/gate berbeda.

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


## 10. Owner-Led Review (GOV-01 Revised)

Ikuti [Owner-Led Review Policy](docs/governance/owner-led-review-policy.md). Proyek tidak mewajibkan reviewer manusia eksternal/non-author karena hanya memiliki satu Project Owner. Pengganti kontrol kualitas adalah exact-SHA diff/scope verification, applicable CI PASS pada Head SHA, ChatGPT technical audit, dokumentasi temuan/residual risk, dan explicit Owner acceptance.

ChatGPT Audit Chat bukan GitHub human reviewer dan tidak boleh mengirim atau mengklaim formal `APPROVE` review. Project Owner adalah satu-satunya pihak yang menerima hasil dan memberikan instruksi merge secara eksplisit. Branch protection tidak boleh mewajibkan non-author approval atau Code Owner review; required CI checks tetap dipertahankan. Status pengaturan GitHub harus diverifikasi langsung dan tidak boleh diasumsikan dari teks kebijakan.


## 11. Persetujuan Owner melalui chat sebelum setiap perubahan

Sebelum mengubah repository, Build Chat wajib menyampaikan proposal bounded change kepada Project Owner melalui chat. Aturan ini berlaku untuk semua jenis perubahan, bukan hanya perubahan strategi:
- source code, bug fix, refactor, dependency, build script;
- parameter, preset `.set`, hash, CSV writer/schema/consumer;
- tests, fixtures, CI, dan tooling;
- ADR, spesifikasi, roadmap, README, governance, dan dokumentasi lain.

Proposal minimal memuat masalah, hasil yang dituju, scope/file terdampak, pendekatan, risiko/kompatibilitas, tes/evidence, dan hal yang dikecualikan. Implementasi baru boleh dimulai setelah Owner menyetujui scope tersebut secara eksplisit melalui chat.

Persetujuan tidak boleh diperluas melalui asumsi. Jika implementasi menemukan kebutuhan baru, konflik spesifikasi, atau perubahan file/scope yang material, hentikan bagian terkait dan minta persetujuan baru. Persetujuan untuk membuat atau memperbarui dokumen tidak otomatis mengizinkan implementasi source code. Persetujuan implementasi juga tidak otomatis mengizinkan merge, release, atau deployment.

Untuk pekerjaan awal, utamakan alur lokal Windows + MetaEditor/MT5 Strategy Tester + Python lokal + CSV yang sudah ada. Debian, OCI, server, dan infrastruktur timezone/trusted-UTC terpisah bukan prasyarat tahap awal; semua keputusan normatif yang sudah disetujui tetap berlaku dan tidak boleh dilewati dengan asumsi pengganti.
