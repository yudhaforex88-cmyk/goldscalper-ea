# Desain Pengendalian Dokumentasi dan Pembagian Tanggung Jawab — GoldScalper EA

**Status:** PROPOSED — tata kelola dokumentasi saja; tidak mengubah keputusan strategi, parameter, atau perilaku EA.  
**Tanggal:** 2026-12-22  
**Basis:** PR #6 HEAD `16647cd1224dae958a181080a1bf40e30bcc214395e5f5063d6942ad4f1280b6`.

## 1. Tujuan

Mencegah dokumen repositori saling bertentangan, status lama dianggap status terkini, atau rekaman audit/evidence tertimpa. Setiap topik harus memiliki satu sumber kebenaran, satu penanggung jawab pemeliharaan, satu pihak yang berwenang menyetujui, dan daftar file turunan yang wajib disinkronkan.

## 2. Pendekatan yang dipertimbangkan

1. **Menambal dokumen satu per satu.** Cepat, tetapi kepemilikan dan kewajiban sinkronisasi tetap tersebar.
2. **Satu kebijakan pengendali + matriks dokumen + aturan PR/CI.** Mempertahankan struktur repo, menetapkan sumber otoritatif, pembagian peran, change-impact matrix, dan pemeriksaan otomatis. **Dipilih** karena menyelesaikan akar masalah dengan perubahan yang terbatas.
3. **Merombak seluruh struktur docs dan memindahkan file.** Ditolak untuk tahap ini karena berisiko memutus link, mengubah path evidence, dan mencampur pengaturan dokumen dengan perubahan strategi.

## 3. Desain yang dipilih

### 3.1 Sumber kebenaran tunggal per domain

- Aturan strategi/arsitektur yang disetujui: `docs/adr-002-alur-logika.md`.
- Status G-01..G-30: `docs/decisions/strategy-decision-register.md`; `docs/open-items.md` hanya indeks ringkas yang harus diperbarui dalam PR yang sama.
- Persetujuan dan rincian skala G-22: teks normatif ADR-002 §8.4 dan amendment A07; `ParamHashContract.mqh` adalah sumber implementasi bersama untuk versi, skala, dan golden vectors yang dikonsumsi MQL5/Python.
- Baseline parameter terkunci: `docs/parameter-inventory.md`; input runtime saat ini: `src/MQL5/Include/GoldScalper/Config/Inputs.mqh`.
- Coding remediation yang telah disetujui: `docs/ADR-CODING-REMEDIATION-B0.md`; coding spec, roadmap, dan dependency manifest adalah dokumen turunan dalam batas status masing-masing.
- Prinsip CSV: ADR-002 §7; rincian skema: `docs/csv-schema.md`; implementasi aktual: MQL5/Python source. Ketiganya harus konsisten.
- Bukti: satu file baru per evidence run di `docs/audit/evidence/`; audit report adalah snapshot untuk exact commit.
- Tata kelola dan pembagian tanggung jawab: `docs/governance/document-control-and-source-of-truth.md` dan `project-roles-and-workflow.md`.
- README adalah pintu masuk; bukan spesifikasi normatif. CHANGELOG hanya catatan perubahan yang benar-benar masuk, bukan live status dashboard.

### 3.2 Pembagian tanggung jawab

- **Project Owner / Strategy Owner:** satu-satunya pemberi keputusan strategi, parameter, formula, status OPEN, dan approval atas perubahan normatif; pemilik acceptance akhir dan merge/release.
- **Architecture & Documentation Coordinator:** menyiapkan ADR/amendment, mengelola register/index, menjaga konsistensi silang, merancang acceptance plan, dan menyiapkan paket audit. Tidak boleh menyetujui proposalnya sendiri sebagai keputusan strategi.
- **Implementation Author:** mengubah source hanya atas dasar keputusan/plan yang berwenang; memperbarui seluruh dokumen implementasi yang terdampak; menyerahkan commit SHA, diff, dan hasil tes. Tidak menjadi auditor independen untuk perubahan yang sama.
- **Independent Audit Team:** membaca exact HEAD, memverifikasi conformance, menulis temuan/review dengan bukti. Tidak mengubah ADR normatif, strategi, atau source dalam peran auditor.
- **MT5 Validation Operator:** menjalankan MetaEditor/Strategy Tester/MT5 di environment Windows yang relevan dan menyerahkan log, build, commit/source hash, serta output. Jika operator bukan Owner, Owner tetap bertanggung jawab atas acceptance.
- **Release Maintainer:** memeriksa seluruh gate dan melakukan merge/tag. Untuk repo ini dijalankan Project Owner; tidak boleh menafsirkan mergeable sebagai acceptance.

### 3.3 Dokumen turunan dan histori

- Dokumen berstatus DRAFT/PROPOSED tidak menjadi aturan implementasi.
- APPROVED belum sama dengan INCORPORATED; teks baru normatif setelah masuk ke ADR-002 dengan tanggal dan riwayat amandemen.
- Summary harus menunjuk sumber normatif dan tidak boleh menduplikasi rumus/angka tanpa alasan.
- Audit report, dated remediation report, dan evidence bersifat append-only. Koreksi dibuat sebagai correction/addendum baru yang merujuk path, SHA, dan alasan; jangan mengganti file rekaman lama.
- Status terkini dicatat pada register aktif yang ditunjuk oleh kebijakan; laporan tanggal lama tetap menjadi bukti historis, bukan status saat ini.
- PR body adalah ringkasan pada saat PR dibuat dan bukan sumber kebenaran jangka panjang.

## 4. Tujuan perubahan file

- Buat dokumen kontrol sebagai peta sumber kebenaran, pemilik dokumen, authority, change-impact matrix, dan prosedur sinkronisasi.
- Selaraskan peran operasional dalam `project-roles-and-workflow.md`.
- Jadikan `CONTRIBUTING.md` sebagai checklist wajib untuk perubahan dokumentasi, evidence, dan PR.
- Tambahkan tautan kontrol ke README.
- Pertahankan `adr-governance-and-repository-hygiene.md` sebagai register historis/proposal yang merujuk kebijakan kontrol, bukan kebijakan duplikat.
- Pulihkan audit report dan MT5 evidence historis yang pada branch PR #6 tergantikan; pindahkan addendum remediation ke nama file baru.
- Kembalikan klarifikasi G-22 yang belum memiliki approval/incorporation eksplisit dari heading duplikat di akhir ADR-002; simpan sebagai proposal audit sampai Owner mengesahkannya.
- Tambahkan pemeriksaan CI untuk tautan Markdown internal, nomor heading bagian yang duplikat, dan perlindungan file audit/evidence historis.

## 5. Non-goals dan batasan

- Tidak mengubah rule strategi, nilai/rentang/step parameter, atau runtime code EA.
- Tidak menghapus ZIP, folder, laporan, atau evidence.
- Tidak mengubah status approval G-01..G-30.
- Tidak mengklaim MetaEditor/MT5 pass baru.
- Tidak merge PR #5 atau PR #6.
- Tidak menjadikan rekomendasi auditor sebagai Owner decision.

## 6. Kriteria penerimaan

1. Setiap domain dokumentasi memiliki satu authoritative path dan maintainer/approver yang jelas.
2. Change-impact matrix menyebut dokumen wajib yang harus ikut berubah untuk strategi, parameter, hash, CSV, source, evidence/audit, dan governance.
3. PR checklist melarang update parsial yang menyebabkan summary/status tertinggal.
4. Rekaman audit/evidence lama dipulihkan dan addendum ditempatkan pada path baru.
5. Tidak ada duplicate section number §8.4 di ADR-002.
6. F-01 menggunakan jumlah input yang benar: 6 optimized double inputs pada kontrak saat ini, bukan 7; setiap perubahan hitungan harus diverifikasi dari Inputs.mqh dan inventory.
7. CI memeriksa link relatif, section-number duplikat, dan perubahan file histori/evidence.
8. CI berjalan pada PR ke branch target selain `main`, termasuk PR dokumen yang menargetkan branch remediation.
9. Dokumen baru secara eksplisit menyatakan bahwa proses governance tidak memberi kewenangan mengubah strategi.
