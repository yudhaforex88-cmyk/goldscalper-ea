# Pengendalian Dokumen dan Sumber Kebenaran — GoldScalper EA

**Status:** OWNER-APPROVED — 2026-12-22. Tata kelola dokumentasi; tidak menetapkan atau mengubah aturan strategi.
**Berlaku untuk:** seluruh branch, batch, PR, audit, evidence, dan dokumen proyek.  
**Pemilik kebijakan:** Project Owner.  
**Pemelihara dokumen:** Architecture & Documentation Coordinator.

## 1. Aturan inti

1. **Satu topik, satu sumber normatif.** Dokumen lain harus menunjuk sumber tersebut; jangan menyalin tabel, angka, atau aturan lengkap ke beberapa tempat.
2. **Keputusan strategi hanya dari Owner.** Catatan auditor, implementasi source, fixture, README, atau PR description tidak dapat menggantikan keputusan Owner.
3. **APPROVED bukan INCORPORATED.** Teks baru berlaku normatif setelah disetujui Owner, dimasukkan ke ADR-002 pada bagian yang tepat, dan dicatat dalam riwayat amandemen.
4. **Dokumen turunan ikut diperbarui pada PR yang sama.** Perubahan satu dokumen tidak boleh meninggalkan README, index, summary, atau register dengan status lama.
5. **Evidence dan audit historis tidak ditimpa.** Tambahkan file baru dengan tanggal dan exact commit SHA; koreksi dibuat sebagai addendum yang merujuk file/versi asal.
6. **Status selalu terikat baseline.** Status build, test, audit, dan acceptance hanya berlaku untuk exact commit SHA yang diuji.
7. **Tidak ada klaim lintas jenis bukti.** CI Python/include lint tidak membuktikan MetaEditor compile, MT5 runtime, Strategy Tester, atau ChatGPT technical audit.
8. **Tidak ada self-certification.** Penulis perubahan tidak boleh mengklaim telah melakukan technical audit independen atas pekerjaannya sendiri. Pemisahan Build Chat dan Audit Chat tetap wajib; Audit Chat adalah kontrol teknis internal, bukan GitHub human reviewer atau sertifikasi eksternal. Persetujuan reviewer non-author tidak diwajibkan secara universal berdasarkan GOV-01 Revised.

## 2. Sumber kebenaran per domain

| Domain | Sumber otoritatif | Dokumen turunan / pelengkap | Pemelihara | Pihak yang menyetujui |
|---|---|---|---|---|
| Aturan strategi dan arsitektur yang disetujui | `docs/adr-002-alur-logika.md` | `docs/architecture.md`, `docs/state-machine.md`, amendment A01–A07 sebagai proposal/rekaman approval | Coordinator | Project/Strategy Owner |
| Status keputusan G-01..G-30 | `docs/decisions/strategy-decision-register.md` | `docs/open-items.md` adalah indeks ringkas | Coordinator | Owner untuk setiap keputusan |
| Riwayat keputusan/amendment | ADR-002 §12–13 setelah inkorporasi | `docs/amendments/ADR-002-A*.md` menyimpan proposal/rincian/approval trace | Coordinator | Owner |
| Baseline parameter terkunci | `docs/parameter-inventory.md` sebagai snapshot; status terbaru pasca-A07 di `docs/amendments/parameter-inventory-status-2026-12-22.md` | `docs/parameters.md` adalah ringkasan | Coordinator | Owner untuk perubahan baseline/strategi |
| Input aktual dan default runtime | `src/MQL5/Include/GoldScalper/Config/Inputs.mqh` | parameter inventory dan dokumen parameter | Implementer | Owner untuk perubahan nilai/rentang/step yang memengaruhi strategi |
| Kontrak normatif hash | ADR-002 §8.4 dan A07 yang telah disetujui/diinkorporasikan | `docs/param-hash.md` adalah panduan implementasi | Coordinator | Owner |
| Data implementasi G-22: versi, scale macro, golden vectors | `src/MQL5/Include/GoldScalper/Config/ParamHashContract.mqh` | Python loader, parity script, test, README | Implementer | Owner untuk perubahan kontrak normatif; auditor memverifikasi parity |
| Coding remediation B0 yang disetujui | `docs/ADR-CODING-REMEDIATION-B0.md` | `docs/coding/ADR-CODING-B0.md`, dependency manifest, implementation roadmap sesuai statusnya | Coordinator / Implementer | Owner untuk perubahan scope/hold point |
| Urutan batch dan prerequisites | ADR-002 §9 dan `docs/coding/implementation-roadmap.md` sesuai status dokumennya | `docs/roadmap.md` adalah ringkasan | Coordinator | Owner untuk scope/decision gate |
| Prinsip dan aturan CSV | ADR-002 §7 | `docs/csv-schema.md` merinci kontrak skema; implementasi writer/consumer harus sesuai | Coordinator / Implementer | Owner untuk arti/versi skema |
| Perilaku kode yang benar-benar berjalan | Source code pada exact commit yang diperiksa | README dan dokumen implementasi tidak boleh mengklaim perilaku yang belum ada di source | Implementer | Owner menerima; auditor memverifikasi |
| Status audit/temuan | Setiap audit report pada exact SHA; status remediasi aktif harus ditautkan ke report/PR terkini | Remediation addendum/register baru; register bertanggal lama adalah snapshot historis | ChatGPT Audit Chat untuk temuan teknis; Coordinator untuk indeks | Owner untuk disposition owner-controlled |
| Bukti build, test, MT5 | File baru di `docs/audit/evidence/` yang mencatat exact SHA dan environment | Link dari audit report / remediation addendum | Eksekutor tes; Coordinator mengindeks | Owner untuk bukti MT5/acceptance |
| Tata kelola dokumen | Dokumen ini dan `project-roles-and-workflow.md` | `CONTRIBUTING.md` menerjemahkan proses ke checklist PR | Coordinator | Owner |
| Gambaran umum proyek | `README.md` | Tautan ke dokumen otoritatif | Coordinator | Owner untuk perubahan arah/claim penting |
| Riwayat rilis | `CHANGELOG.md` | VERSION dan metadata versi sesuai version contract | Implementer / Coordinator | Owner untuk rilis |


### Pemetaan modul MQL5

Tabel ini memetakan kelompok arsitektur ke lokasi implementasi. ADR-002 tetap sumber normatif untuk perilaku/kontrak; path source menunjukkan implementasi yang tersedia pada exact HEAD. Modul yang belum memiliki folder source ditandai sebagai rencana, bukan dianggap sudah diimplementasikan.

| Kelompok | Sumber normatif / desain | Lokasi source saat tersedia | Status baseline B0 |
|---|---|---|---|
| Market | ADR-002 §§2, 3, 5.1–5.2 | `src/MQL5/Include/GoldScalper/Market/` | Folder tersedia; isi harus dinilai pada exact commit |
| Signal | ADR-002 §§3.1, 5.3 | `src/MQL5/Include/GoldScalper/Signal/` | Belum menjadi folder implementasi; direncanakan pada B4 |
| Filters | ADR-002 §§2, 3.1, 5.5 | `src/MQL5/Include/GoldScalper/Filters/` | Folder tersedia; perilaku yang belum dibangun tetap mengikuti status batch |
| Risk | ADR-002 §§2, 3.1, 5.5–6 | `src/MQL5/Include/GoldScalper/Account/`, `Filters/`, dan `Config/` untuk kontrak terkait | Implementasi RiskGate/LotCalculator penuh direncanakan pada B5; jangan menyimpulkan folder ini sudah lengkap |
| Trade | ADR-002 §§2, 3.1, 5.4–5.6 | `src/MQL5/Include/GoldScalper/Trade/` | Belum menjadi folder implementasi; OrderExecutor/BasketManager/ExitManager direncanakan pada B6 |
| Logging | ADR-002 §§2, 3.1, 7 | `src/MQL5/Include/GoldScalper/Logging/` | Folder tersedia; kontrak CSV rinci di `docs/csv-schema.md` |

`Core/` dan `Config/` adalah fondasi lintas modul, bukan pengganti kategori Market/Signal/Filters/Risk/Trade/Logging.

**Catatan interpretasi:** “Sumber otoritatif” tidak berarti dokumen itu boleh menyimpang dari ADR-002. ADR-002 tetap satu-satunya sumber normatif untuk keputusan strategi/arsitektur. File source adalah bukti implementasi aktual, bukan sumber persetujuan strategi. File dengan status DRAFT/PROPOSED tidak boleh dipakai sebagai instruksi implementasi yang mengisi keputusan OPEN.

## 3. Pembagian tanggung jawab

Matriks RACI tunggal berada di [Project Roles and Workflow, §3](project-roles-and-workflow.md#3-responsibility-matrix). Dokumen ini tidak menyalin matriks tersebut agar tidak tercipta dua sumber yang dapat menyimpang. Batas kewenangan kebijakan pada §1 tetap berlaku.

## 4. Prosedur sinkronisasi dokumen

### 4.1 Sebelum perubahan

1. Buat satu Issue/PR dengan scope dan acceptance criteria.
2. Identifikasi domain pada tabel §2 dan catat sumber normatifnya.
3. Tentukan apakah perubahan bersifat strategi, parameter, implementasi, schema, evidence, atau tata kelola.
4. Jika ada keputusan strategi/parameter/arti schema yang belum APPROVED, jangan mengisi nilai dari kode atau rekomendasi audit.

### 4.2 Saat mengubah

1. Ubah sumber otoritatif terlebih dahulu untuk keputusan yang memang disetujui.
2. Catat approval Owner dengan teks keputusan, tanggal, alasan, dan referensi evidence.
3. Ubah source code dan tes hanya sesuai keputusan/plan yang disetujui.
4. Perbarui dokumen turunan yang terkena dampak pada PR yang sama; jika tidak relevan, nyatakan alasan tidak berubah pada PR.
5. Jangan menyalin ulang tabel normatif ke README atau summary. Gunakan link dan ringkasan singkat.
6. Tambah evidence sebagai file baru yang terikat exact commit SHA setelah tes benar-benar dijalankan.

### 4.3 Change-impact matrix

| Jenis perubahan | Wajib diperiksa/diperbarui dalam PR yang sama |
|---|---|
| Aturan strategi, formula, urutan event, state machine | Decision register → approval Owner → ADR-002 + riwayat amandemen → skenario/tes → ringkasan terkait |
| Status keputusan G-01..G-30 | `strategy-decision-register.md` → `open-items.md` → prerequisites roadmap/plan terdampak |
| Default, range, step, atau membership parameter | Owner decision bila memengaruhi strategi → parameter inventory → Inputs.mqh → parameter summary/tests; bila optimized/hash member berubah, juga ADR-002 §8.4/A07/ParamHashContract/Python/MQL5 vectors |
| Hash version/scale/canonicalization | ADR-002 §8.4 + A07 → ParamHashContract.mqh → Python loader/tests → MQL5 implementation/parity script → `docs/param-hash.md` → README/CHANGELOG bila relevan |
| Arti/kolom/tipe CSV | ADR-002 §7 → `docs/csv-schema.md` → writer dan semua consumer/parser → schema migration/tests → contoh/evidence baru |
| Dependency, API internal, atau coding convention | Coding ADR/manifest/roadmap → source implementation → lint/tests → CONTRIBUTING hanya bila proses berubah |
| Perubahan hasil tes/build | CI run atau log baru → evidence baru dengan exact SHA/tool version → audit report/addendum baru → PR summary |
| Temuan audit dan disposition | Laporan audit asal tetap utuh → remediation addendum/register baru → source/doc fix dalam PR terpisah atau terikat temuan → re-review exact HEAD |
| Tata kelola/struktur dokumentasi | Dokumen kontrol → roles/workflow → CONTRIBUTING → README index → lint/test CI |

### 4.4 Sebelum PR dinyatakan siap

- Semua dokumen wajib pada change-impact matrix telah diperbarui atau dikecualikan dengan alasan tertulis.
- Tidak ada duplicate numbered section, broken local link, atau dua file yang mengklaim sebagai sumber normatif untuk keputusan sama.
- Status dokumen, keputusan, audit finding, dan evidence memakai vocabulary yang sesuai; APPROVED tidak disamakan dengan INCORPORATED.
- PR mencantumkan base SHA, head SHA, file yang diubah, tes yang benar-benar dijalankan, evidence yang terkait, temuan yang masih OPEN, dan gate yang belum diverifikasi.
- ChatGPT technical audit dilakukan pada exact HEAD, bukan pada nama branch saja.

### 4.5 Persetujuan Owner sebelum setiap paket perubahan

Setiap paket perubahan repository wajib memperoleh persetujuan eksplisit Project Owner melalui chat sebelum implementasi, termasuk perubahan kecil, bug fix, refactor, test, tooling, parameter/preset, CSV, dan dokumentasi. Persetujuan harus merujuk proposal yang menyebut tujuan, scope/file terdampak, pendekatan, risiko, tes/evidence, dan pengecualian.

Persetujuan berlaku hanya untuk scope proposal tersebut. Perluasan scope, perubahan pendekatan yang material, atau kebutuhan keputusan baru mengharuskan Build Chat berhenti dan meminta persetujuan baru. Persetujuan dokumen tidak otomatis mengotorisasi perubahan source; persetujuan implementasi tidak otomatis mengotorisasi merge, release, atau deployment.

Owner approval through chat is the change authorization gate. CI, technical audit, and MT5 evidence are subsequent verification controls; none substitutes for prior Owner approval.

## 5. Status dokumen, keputusan, dan evidence

Ketiga jenis status ini berbeda dan tidak boleh saling menggantikan.

### Status lifecycle dokumen
- **DRAFT:** belum lengkap.
- **PROPOSED:** lengkap untuk ditinjau, belum disetujui.
- **APPROVED:** isi/scope persis disetujui Owner; belum tentu sudah normatif.
- **INCORPORATED:** teks normatif sudah masuk ADR-002 dan riwayat amandemen diperbarui.
- **SUPERSEDED:** digantikan oleh versi yang lebih baru; tetap disimpan.
- **HISTORICAL:** snapshot masa lalu; tidak menyatakan keadaan branch terkini.

### Status keputusan
Ikuti vocabulary pada `docs/decisions/strategy-decision-register.md`. APPROVED baru menjadi INCORPORATED setelah ADR-002 dan riwayatnya diperbarui.

### Status evidence
Gunakan PASS, FAIL, PARTIAL, atau NOT VERIFIED sesuai pekerjaan yang dijalankan. Setiap status berlaku hanya untuk exact commit SHA, konfigurasi input, environment, dan test scope yang dicatat.

## 6. Aturan immutable audit/evidence

1. Jangan mengedit atau menghapus laporan audit bertanggal, remediation register snapshot, atau evidence yang telah diterbitkan.
2. Setiap audit baru menggunakan file baru dengan tanggal dan identitas baseline yang jelas; rekomendasi/temuan lama tidak dihapus.
3. Setiap koreksi bukti menggunakan correction/addendum baru yang menyebut path asli, SHA/blob lama, alasan koreksi, dan SHA/blob pengganti bila ada.
4. Evidence wajib menyebut commit/source hashes, environment/build, command/cara menjalankan, hasil mentah atau artefak, dan batasan.
5. Evidence owner-supplied harus dilabeli owner-supplied. Evidence auditor hanya dapat disebut independent reproduction jika auditor benar-benar menjalankan ulang proses tersebut.
6. CI membandingkan perubahan terhadap base commit tepercaya. Allowlist dibaca dari base, bukan working tree kandidat; saat allowlist belum ada di base, bootstrap memakai hash restorasi yang dipatok di linter dan file allowlist baru wajib identik dengan pin tersebut. Semua file yang sudah ada di `docs/audit/` append-only, termasuk log/evidence non-Markdown. Perubahan linter, workflow, CODEOWNERS, dan allowlist memerlukan pemeriksaan scope/evidence dan acceptance Project Owner sesuai GOV-01 Revised. Jangan menyatakan branch protection atau required checks aktif sebelum pengaturan GitHub diverifikasi langsung; jangan mewajibkan non-author approval sebagai required check.

## 7. Pencegahan konflik dan sinkronisasi berulang

- README adalah indeks, bukan tempat menyalin status audit.
- `open-items.md` adalah indeks, bukan register keputusan.
- `docs/roadmap.md`, `docs/architecture.md`, `docs/state-machine.md`, `docs/parameters.md`, dan `docs/param-hash.md` adalah summary/panduan turunan sesuai banner pada masing-masing dokumen.
- Dated audit reports, WP notes, dan remediation snapshots adalah arsip, bukan live status board.
- PR description adalah ringkasan pada saat PR dibuat; ketika HEAD berubah, ringkasan harus direkonsiliasi.
- Bila linter atau reviewer menemukan konflik, hentikan perubahan yang tergantung pada bagian itu; perbaiki sumber otoritatif terlebih dahulu dan baru sinkronkan turunannya.

## 8. Ruang lingkup persetujuan

Kebijakan ini hanya mengatur kepemilikan, urutan perubahan, sinkronisasi, histori, dan validasi dokumentasi repositori. Dokumen ini tidak mengesahkan strategi, tidak mengubah keputusan G-01..G-30, tidak mengubah parameter, dan tidak mengizinkan perubahan MQL5 runtime di luar ADR/coding plan yang telah disetujui.

## 9. Catatan persetujuan Owner

Pada 2026-12-22, Project Owner menyetujui kebijakan pengendalian dokumen dan sumber kebenaran ini, termasuk matriks otoritas, kewajiban sinkronisasi dalam PR yang sama, dan perlindungan histori audit/evidence. Persetujuan ini terbatas pada tata kelola dokumentasi; tidak mengubah atau menyetujui aturan strategi, parameter, atau perilaku runtime EA.

## 10. Review and acceptance policy — GOV-01 Revised (2026-12-26)

The controlling review policy is [Owner-Led Review Policy](owner-led-review-policy.md). The Project Owner has approved a single-owner workflow without a mandatory external non-author reviewer. Accordingly, clauses in earlier process text that prohibit self-approval by requiring an independent human reviewer are superseded for routine PR acceptance.

This does not permit an author to claim that their own work received an independent audit. Build Chat and Audit Chat remain separate workflow roles; ChatGPT Audit Chat provides exact-SHA technical audit but is not a GitHub human reviewer or Code Owner approval. The Project Owner alone records acceptance and authorizes merge.

Mandatory evidence remains exact-SHA diff/scope review, applicable CI success, technical audit, documented findings/residual risks, and Owner acceptance. Environment-specific evidence remains distinct and mandatory where applicable. Branch protection must not require non-author approval or Code Owner review under this policy. Administrative settings are UNVERIFIED until inspected in GitHub; this document alone does not change them.
