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
7. **Tidak ada klaim lintas jenis bukti.** CI Python/include lint tidak membuktikan MetaEditor compile, MT5 runtime, Strategy Tester, atau independent review.
8. **Tidak ada self-approval.** Penulis perubahan tidak bertindak sebagai auditor independen untuk perubahan yang sama.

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
| Status audit/temuan | Setiap audit report pada exact SHA; status remediasi aktif harus ditautkan ke report/PR terkini | Remediation addendum/register baru; register bertanggal lama adalah snapshot historis | Independent Auditor untuk temuan; Coordinator untuk indeks | Owner untuk disposition owner-controlled |
| Bukti build, test, MT5 | File baru di `docs/audit/evidence/` yang mencatat exact SHA dan environment | Link dari audit report / remediation addendum | Eksekutor tes; Coordinator mengindeks | Owner untuk bukti MT5/acceptance |
| Tata kelola dokumen | Dokumen ini dan `project-roles-and-workflow.md` | `CONTRIBUTING.md` menerjemahkan proses ke checklist PR | Coordinator | Owner |
| Gambaran umum proyek | `README.md` | Tautan ke dokumen otoritatif | Coordinator | Owner untuk perubahan arah/claim penting |
| Riwayat rilis | `CHANGELOG.md` | VERSION dan metadata versi sesuai version contract | Implementer / Coordinator | Owner untuk rilis |

**Catatan interpretasi:** “Sumber otoritatif” tidak berarti dokumen itu boleh menyimpang dari ADR-002. ADR-002 tetap satu-satunya sumber normatif untuk keputusan strategi/arsitektur. File source adalah bukti implementasi aktual, bukan sumber persetujuan strategi. File dengan status DRAFT/PROPOSED tidak boleh dipakai sebagai instruksi implementasi yang mengisi keputusan OPEN.

## 3. Pembagian tanggung jawab

Gunakan RACI berikut: **R** = melakukan pekerjaan; **A** = akuntabel/approval final; **C** = dimintai masukan; **I** = diberi informasi.

| Aktivitas | Project Owner | Architecture & Documentation Coordinator | Implementation Author | Independent Audit Team | MT5 Validation Operator |
|---|---:|---:|---:|---:|---:|
| Menetapkan arah/scope strategi | A/R | C | I | C | I |
| Menyetujui nilai, formula, dan keputusan OPEN | A/R | C | I | C | I |
| Menyusun ADR/amendment dan acceptance plan | A | R | C | C | I |
| Menjaga decision register, index, dan doc map | A | R | C | C | I |
| Menulis/mengubah source code | A untuk scope | C / coordinator | R | I | I |
| Memperbarui dokumen implementasi yang terdampak | A untuk dokumen normatif | R/koordinasi | R untuk rincian source/test | C | C |
| Menjalankan tes otomatis/CI | A untuk acceptance | C | R | R jika audit melakukan reproduksi | I |
| Menjalankan MetaEditor/MT5 dan mengumpulkan evidence | A | C | C | tidak menggantikan operator | R |
| Audit independen pada exact HEAD | A untuk menerima disposition | C | C/menjawab temuan | R | C |
| Menentukan closure temuan yang memerlukan Owner decision | A/R | C | C | memberikan verdict | C |
| Merge, tag, dan release | A/R | C | I | C | I |

### Batas kewenangan

- Coordinator boleh menulis draft dan merapikan konsistensi, tetapi tidak boleh mengubah status OPEN menjadi APPROVED tanpa bukti keputusan Owner.
- Implementer boleh memilih detail teknis yang sudah diizinkan oleh ADR dan coding plan; jika detail tersebut memengaruhi strategi, parameter, identitas hash normatif, atau arti schema, pekerjaan berhenti sampai Owner menyetujui amandemen.
- Auditor hanya menilai baseline yang disebutkan. Auditor tidak menetapkan aturan, mengubah ADR, atau mengimplementasikan temuannya dalam peran audit.
- MT5 Operator hanya menyatakan hasil yang benar-benar dieksekusi dan harus menyebutkan commit/source hash, build, log, input, dan keterbatasan uji.
- Project Owner adalah pihak yang memutuskan apakah hasil audit/tes cukup untuk acceptance dan merge.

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
- Independent review dilakukan pada exact HEAD, bukan pada nama branch saja.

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
6. CI menolak modifikasi/penghapusan snapshot audit/evidence yang sudah ada, kecuali pemulihan historis yang telah dipatok ke exact content hash dalam allowlist kontrol.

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
