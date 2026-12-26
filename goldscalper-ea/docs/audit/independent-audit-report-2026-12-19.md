# Laporan Audit Independen — Dokumentasi ADR, Evaluasi CSV, dan Kontrak Coding B0

**Repositori:** `yudhaforex88-cmyk/goldscalper-ea` · **PR:** #3 (Draft) · **Branch:** `build/b0-foundation`
**HEAD yang diaudit:** `21cd7bd0ad25a77263de25783c392b94fe978e91e0ba99998fb4c94b955a4eab`
**Dasar permintaan:** `docs/audit/independent-audit-handoff.md` (§§1–5)
**Tanggal:** 19 Desember 2026
**Lokasi yang disarankan di repo:** `docs/audit/independent-audit-report-2026-12-19.md`

---

## 0. Cara membaca laporan ini

### 0.1 Klasifikasi bukti (wajib, handoff §2)

| Kode | Arti |
|---|---|
| **[V]** | Terverifikasi: dapat ditunjuk pada berkas/baris, atau direproduksi dengan perintah/pemeriksaan yang disebutkan |
| **[I]** | Inferensi auditor dari bukti [V]; alasan ditulis eksplisit; dapat salah bila asumsi disebut berubah |
| **[U]** | Usulan auditor. **Bukan keputusan strategi dan bukan nilai default.** Tidak boleh diadopsi tanpa persetujuan pemilik strategi bila menyentuh aturan strategi |

### 0.2 Skala keparahan dan pemblokiran

| Keparahan | Arti |
|---|---|
| **Kritis** | Membuat gerbang tidak dapat dinyatakan lulus atau membuat kontrak tidak dapat diimplementasikan secara benar |
| **Tinggi** | Cacat yang hampir pasti menimbulkan bug desain, bias evaluasi, atau perbedaan tafsir antar implementor |
| **Sedang** | Celah atau inkonsistensi yang harus ditutup sebelum batch terkait, tetapi punya jalan keluar yang jelas |
| **Rendah** | Kebersihan dokumen, rujukan, atau konsistensi kecil |

Kolom **Memblokir** menyebut batch (B0–B8) yang tidak boleh dimulai/ditutup sebelum temuan ditangani.

### 0.3 Basis "aturan strategi yang berlaku"

Tidak ada keputusan strategi yang berstatus APPROVED atau INCORPORATED (register: semua OPEN; amandemen A01–A04: Proposed; ADR-002: Proposed). Maka "perilaku yang diharapkan di bawah aturan yang berlaku" dalam laporan ini berarti **teks ADR-002 saat ini apa adanya**. Bila teks itu sendiri tidak menentukan perilaku, laporan menyatakan *tidak dapat ditentukan dari aturan yang berlaku* dan tidak mengisi default.

### 0.4 Konvensi ID

ID `L-`, `G-`, `O-`, `D-` dipertahankan dari audit sebelumnya. Temuan baru memakai ID stabil per jenis audit: `AR-` (arsitektur), `TS-` (temporal/state), `RS-` (risiko/keputusan strategi), `CV-` (CSV/dataset), `BC-` (kontrak coding B0), `GV-` (tata kelola). Usulan entri register memakai ID sementara `G-13` dan seterusnya (pemilik register menetapkan ID final).

### 0.5 Batas audit (wajib dibaca)

- Ini audit **dokumen dan kontrak**. **Bukan** kompilasi MetaEditor, **bukan** bukti paritas MQL5↔Python runtime, **bukan** sertifikasi perilaku MQL5. Tidak ada gerbang B0 yang saya nyatakan lulus berdasarkan tes Python, lint, atau tinjauan dokumen.
- Selisih HEAD terhadap `45ac0cb` (HEAD audit sebelumnya) hanya berisi 15 berkas dokumen; **kode MQL5, `tools/`, `scripts/`, dan `.github/` tidak berubah** [V: `git diff --stat 45ac0cb HEAD -- src tools scripts .github` kosong]. Seluruh temuan kode B0 (D-01…D-09) dari audit sebelumnya karenanya masih berlaku pada HEAD ini.
- Halaman Actions untuk HEAD terbaru tidak dapat dibuka dari lingkungan audit. Status CI pada `21cd7bd` **tidak diverifikasi**. Karena `ci.yml` tidak berubah, penyebab kegagalan run #15 (checkout SHA-1 vs repositori SHA-256) diperkirakan masih ada [I].
- Issue #2 tidak dapat dibaca pada audit sebelumnya (rate limit); tidak diperiksa ulang.

---

## 1. Ringkasan eksekutif

### 1.1 Verdict terpisah per jenis audit (handoff §5.1)

| Audit | Verdict | Memblokir | Alasan singkat |
|---|---|---|---|
| **A. Arsitektur dan konsistensi ADR** | **TIDAK LULUS (bersyarat)** | B3, B4, B6 | Kepemilikan keputusan belum tunggal: `RR_BELOW_MIN`/`MinRR` yatim setelah A01; TP/SL berpotensi punya dua pemilik (TradePlanner vs ExitManager); A01 tidak memuat tabel pemilik/dependensi yang dijanjikan rencana |
| **B. Temporal dan state machine** | **TIDAK LULUS** | B3, B4, B6 | Tabel transisi zona A02 tidak lengkap dan punya pembacaan yang merusak Bounce; perilaku pending setelah SL/TP/BE tidak ditentukan; tidak ada state sebagian-terisi; batas hitung jendela belum diputuskan |
| **C. Risiko dan batas keputusan strategi** | **LULUS BERSYARAT** | B1–B8 sesuai tabel §6.3 | G-01…G-12 dipertahankan OPEN dengan benar dan tidak ada default yang disimpulkan; tetapi register tidak lengkap (≥16 keputusan pemilik tanpa ID) dan prasyarat roadmap tidak lengkap |
| **D. CSV, dataset, anti-overfitting** | **LULUS BERSYARAT** | B4, B7, B8 | Kerangka kontrol benar dan konsisten dengan temuan O-series, tetapi 0 dari 14 kontrol O berstatus PASS penuh; counterfactual "opsional", urutan pembekuan split bersifat melingkar, "research risk mode" tidak terdefinisi |
| **E. Kontrak coding B0 dan kesiapan build** | **TIDAK SIAP** | B0 (semua gerbang) | Opsi presisi hash #1 tidak dapat diimplementasikan di MQL5; kelengkapan `constants_hash` tidak mungkin dipenuhi selama konstanta perilaku masih OPEN; 5 dari 5 gerbang B0 berstatus NOT VERIFIED |
| **F. Tata kelola dan kebersihan repo** | **LULUS BERSYARAT** | pemakaian dokumen sebagai basis implementasi | Struktur dan status banner benar; tetapi label [V]/[I]/[U] hilang, L-14 tanpa dokumen disposisi, tidak ada jalur amandemen untuk perubahan ADR §7 dan §8.4, dan dokumen lama (csv-schema, parameters, state-machine) masih memuat aturan yang akan diubah |

**Kesimpulan menyeluruh:** set dokumen ini **siap diaudit dan siap diperbaiki, belum siap disetujui**. Tidak ada temuan yang mengharuskan pencabutan arah desain (Market → Signal → Risk → Trade; ADR-002 sebagai sumber normatif tunggal; amandemen sebagai proposal). Temuan terpenting adalah **kekosongan kepemilikan** pada titik-titik yang dihubungkan oleh amandemen, bukan kesalahan arah.

### 1.2 Hitungan temuan baru

| Audit | Tinggi | Sedang | Rendah | Total |
|---|---:|---:|---:|---:|
| A. Arsitektur | 3 | 3 | 0 | 6 |
| B. Temporal/state | 3 | 5 | 0 | 8 |
| C. Risiko/keputusan | 3 | 2 | 0 | 5 |
| D. CSV/dataset | 4 | 4 | 1 | 9 |
| E. Kontrak coding B0 | 2 | 7 | 0 | 9 |
| F. Tata kelola | 0 | 7 | 1 | 8 |
| **Total** | **15** | **28** | **2** | **45** |

Tidak ada temuan berkeparahan Kritis; tidak ada temuan yang menyatakan kerusakan arah desain. Matriks status (L-01…L-14, O-01…O-14, D-01…D-09) dilaporkan terpisah pada §2.2, §5.2, dan §7.2 dan tidak dihitung di sini.

### 1.3 Sepuluh temuan yang paling perlu ditindaklanjuti lebih dulu

1. **AR-01** — `RR_BELOW_MIN` dan `MinRR` tidak punya pemilik setelah A01 (SignalBuilder dilarang menghitung RR; RiskGate tidak diberi tugas itu).
2. **AR-02** — A01 tidak menyebut ExitManager; TP/SL/BE dinamis berpotensi dihitung dua kali oleh dua modul.
3. **TS-03** — Tidak ada aturan pending OP2/OP3 saat SL/TP/BE terkena; A03.4 bertentangan dengan ADR §5.4 tentang kapan basket CLOSED.
4. **TS-02** — Tabel transisi zona A02 tidak lengkap; satu pembacaan wajar membuat setiap Bounce yang berhasil menginvalidasi zonanya.
5. **BC-01** — Opsi presisi #1 ("teks desimal yang diketik pengguna") mustahil di MQL5 karena `input double` tidak membawa teks asli.
6. **BC-02** — Gerbang B0 mensyaratkan `constants_hash` lengkap, padahal konstanta perilaku masih OPEN.
7. **CV-01** — Counterfactual bersifat "opsional" dan tanpa satu pun konvensi yang diputuskan, sementara seleksi ambang T2 bergantung padanya.
8. **CV-02** — Urutan pembekuan split melingkar: split harus beku sebelum percobaan pertama, tetapi merujuk manifest dataset yang berisi *interval aktual* dari run yang belum ada.
9. **CV-06** — "Research risk mode" dipakai oleh protokol dan manifest, tetapi tidak ada di ADR-002, A04, `Inputs.mqh`, maupun `Constants.mqh`; ia mengubah perilaku risiko.
10. **RS-02** — Minimal 16 keputusan pemilik yang dibutuhkan batch B1–B8 tidak punya baris di register (lihat §6.3).

---

## 2. Audit A — Arsitektur dan konsistensi ADR

**Berkas:** `docs/adr-002-alur-logika.md`, `docs/amendments/ADR-002-A01…A04`, `docs/architecture.md`, `docs/state-machine.md`

### 2.1 Pemeriksaan terhadap daftar periksa handoff §1.A

| Butir | Hasil | Bukti |
|---|---|---|
| ADR-002 satu-satunya sumber normatif; amandemen tidak menciptakan sumber bersaing | **LULUS bersyarat** | Tiap amandemen berstatus "Proposed amendment; not effective…" (A01–A04, baris 3); ADR-002 §13 menyatakan hal yang sama. Syarat: dokumen lama yang memuat aturan serupa belum ditandai "menunggu amandemen" (GV-06) |
| Kepemilikan keputusan tunggal Market → Signal → Risk → Trade | **GAGAL** | AR-01, AR-02 |
| Tanggung jawab SignalBuilder/TradePlanner/RiskGate/BasketManager/ExitManager/OrderExecutor tidak tumpang tindih | **SEBAGIAN** | SignalBuilder, RiskGate, OrderExecutor jelas (A01.1, baris 15–19); TradePlanner vs ExitManager tidak (AR-02); orkestrator alur tidak disebut (AR-03) |
| L-01…L-14 masing-masing punya disposisi yang dapat ditelusuri | **13 dari 14** | L-14 tidak punya dokumen disposisi (GV-01). Lihat §2.2 |
| Amandemen tidak diam-diam menjadi normatif atau mengubah aturan strategi tanpa persetujuan | **LULUS** | Banner status; ADR §13; tidak ada perubahan teks normatif §§1–11 pada diff selain §12–§13 [V: `git diff 45ac0cb HEAD -- docs/adr-002-alur-logika.md` hanya menambah baris riwayat dan §13] |

### 2.2 Matriks disposisi L-01…L-14

| ID | Dokumen disposisi | Status | Sisa masalah (rujukan temuan) |
|---|---|---|---|
| L-01 | A01.1 (baris 13–21) | Proposed | AR-01, AR-02, AR-03 |
| L-02 | A01.2 (baris 23–31) | Proposed | AR-04 |
| L-03 | A02.1 (baris 11–20) | Proposed | TS-01 |
| L-04 | A02.2 (baris 22–26) | Proposed | Teks ADR §5.1 baris 112 ("maks 2") masih ada sampai amandemen di-incorporate; sentuhan pada bar pembuat pivot OPEN tanpa ID register (RS-02) |
| L-05 | A04.1 (baris 11–17) | Proposed | RS-01; rujukan melingkar masih ada di ADR §6.1 baris 181 dan `parameters.md` baris 31 [V] |
| L-06 | A02.3 (baris 28–49) | Proposed | TS-02 |
| L-07 | A04.2 (baris 19–28) | Proposed | TS-07 |
| L-08 | A03.1 (baris 11–18) | Proposed | Dapat diterima; menunggu penyelarasan token CSV (AR-05) |
| L-09 | A03.2–A03.4 (baris 20–49) | Proposed | TS-03, TS-04, TS-06 |
| L-10 | A01.3 (baris 33–42) | Proposed | TS-05 |
| L-11 | A01.4 (baris 44–46) | Proposed | AR-05 |
| L-12 | A01.5 (baris 48–59) | Proposed | Daftar field konseptual memadai; field per-OP/Basket mengikuti A03 |
| L-13 | A03.3 (baris 26–40) | Proposed | TS-06 |
| L-14 | **tidak ada** (hanya baris "Governance" di design spec §4, baris 64) | **Tanpa disposisi** | GV-01 |

### 2.3 Temuan

#### AR-01 — `RR_BELOW_MIN` dan `MinRR` yatim setelah A01
- **Klasifikasi:** [V] · **Keparahan:** Tinggi · **Memblokir:** B4
- **Lokasi:** ADR-002 §3.3 (baris 66, kode `RR_BELOW_MIN`), §5.3 langkah 4 (baris 128); A01.1 (baris 15–17); A01.2 (baris 27–31); `docs/decisions/strategy-decision-register.md`
- **Bukti:** ADR §5.3 menugaskan pemeriksaan RR ke SignalBuilder. A01.1 melarang SignalBuilder "calculate or own SL, TP, RR" (baris 16) dan memberi RR kepada `TradePlanner`. A01.1 baris 19 membatasi RiskGate pada "exposure approval and lot/margin validation". Tidak ada klausa yang menunjuk modul yang membandingkan `RR` dengan `MinRR` dan menerbitkan `RR_BELOW_MIN`. Pencarian `RR_BELOW_MIN|MinRR` di `docs/amendments`, `docs/evaluation`, `docs/coding`, `docs/decisions` tidak menghasilkan satu pun baris [V: grep]. `MinRR` adalah parameter T2 ("sinyal mana yang lolos", ADR §8.1) sehingga letak evaluasinya menentukan apakah ia tercatat di `signals` (G2) atau `entry_attempts`.
- **Perilaku yang diharapkan (teks saat ini):** RR OP1 diperiksa pada pembentukan sinyal (§5.3) dan penolakannya adalah alasan tingkat sinyal.
- **Dampak implementasi:** implementor B4 tidak bisa memutuskan apakah menolak sinyal (dan mencatat di `signals`) atau meloloskannya ke gate. Presisi per bucket skor (metrik T2, ADR §8.2) berubah tergantung pilihan.
- **Koreksi minimal [U]:** tetapkan di A01 bahwa pemeriksaan `RR ≥ MinRR` dilakukan oleh pemilik tunggal pada tahap sinyal menggunakan `TradePlan` hasil `TradePlanner` (hasilnya `signal_reject_reason = RR_BELOW_MIN`), atau pindahkan eksplisit ke tahap entry beserta konsekuensi untuk G2. Pilih salah satu; jangan dibiarkan implisit.
- **Persetujuan pemilik:** **Ya** (menentukan di mana parameter T2 `MinRR` bekerja).

#### AR-02 — TradePlanner dan ExitManager: dua pemilik TP/SL/BE
- **Klasifikasi:** [V] bagian "A01 tidak menyebut ExitManager"; [I] bagian risiko duplikasi · **Keparahan:** Tinggi · **Memblokir:** B4 (rencana SIGNAL_ONLY), B6
- **Lokasi:** ADR-002 §2 (baris 34: "TP, BE, SL ketat, flatten = ExitManager"); §5.4 (baris 139: TP dipotong zona H1 lawan, BE dari struktur M5); A01.1 (baris 17, 21)
- **Bukti:** A01.1 membuat `TradePlanner` menghasilkan "entry reference, SL/TP references, RR, and the planned OP structure". ExitManager tidak muncul sama sekali dalam A01 [V: A01 tidak memuat kata "ExitManager"]. ADR §5.4 membuat TP dan BE bergantung pada keadaan yang berubah: zona H1 lawan (berubah di T2) dan struktur M5 (berubah di T4).
- **Perilaku yang diharapkan:** TP/BE/SL ketat dimiliki ExitManager (ADR §2). Rencana awal (untuk RR) dan manajemen berjalan harus memakai rumus yang sama.
- **Dampak implementasi:** bila TradePlanner menghitung TP awal dan ExitManager menghitung ulang TP dinamis dengan kode terpisah, RR yang dipakai sinyal/risk bisa berbeda dari RR yang dikelola saat basket hidup; G3 (R per basket) kehilangan konsistensi.
- **Koreksi minimal [U]:** definisikan bahwa rumus SL/TP/BE berada di satu pustaka murni (TradePlanner) yang dipanggil ExitManager untuk perhitungan ulang; tambahkan ExitManager ke tabel dependensi; nyatakan siapa pemilik *nilai TP berjalan* setelah fill.
- **Persetujuan pemilik:** Ya untuk pemilik rumus (terkait G-04); keputusan struktur dependensi bersifat arsitektural.

#### AR-03 — A01 tidak memuat tabel pemilik/dependensi; lapisan TradePlanner dan orkestrator tidak ditentukan
- **Klasifikasi:** [V] · **Keparahan:** Sedang · **Memblokir:** B0 (D-06 lint), B4
- **Lokasi:** A01 seluruhnya (0 tabel Markdown [V: hitung baris tabel]); ADR-002 §3.1 (baris 43–50); `docs/superpowers/plans/…coding-plan.md` Task 1 "Produces" (baris 49); `docs/coding/ADR-CODING-B0.md` §4 (baris 44–51)
- **Bukti:** Rencana (baris 49) menyatakan amandemen menghasilkan "owner table, dependency table, state transition tables, enums/reason mappings, invariants, and acceptance scenarios". A01 hanya berisi prosa. Tabel dependensi ADR §3.1 tidak diubah, sedangkan lint (ADR-CODING §4) membandingkan include dengan tabel itu. `TradePlanner` dan `SignalContext` tidak ditempatkan pada lapisan mana pun (Market/Signal/Risk/Trade); alur A01.1 baris 21 tidak menyebut pemanggil (EA `OnTick`? BasketManager?). ADR §3.1 baris 47 menetapkan BasketManager memanggil RiskGate; A01 menuliskan `RiskGate(TradePlan, GuardSnapshot)` tanpa pemanggil.
- **Dampak:** lint tidak dapat diverifikasi terhadap kontrak baru; implementor menebak lokasi berkas/modul dan arah panggilan.
- **Koreksi minimal [U]:** tambahkan ke A01 (a) tabel pemilik baru, (b) tabel "boleh memanggil" untuk SignalBuilder, TradePlanner, RiskGate, BasketManager, ExitManager, OrderExecutor, (c) satu kalimat penunjuk orkestrator (mis. fungsi alur EA) dan lapisan TradePlanner.
- **Persetujuan pemilik:** Tidak untuk format; ya untuk keputusan lapisan.

#### AR-04 — `entry_attempts` tidak memiliki kunci per-OP/basket
- **Klasifikasi:** [V] bagian kolom; [I] bagian volume · **Keparahan:** Sedang · **Memblokir:** B4/B6 (skema), B7
- **Lokasi:** A01.2 (baris 27–31); A01.5 `EntryAttempt` (baris 58: "attempt id, signal id, timestamp/bar, stage, result, and reason"); A03.3 (baris 36–37, 40); `csv-evaluation-protocol.md` §2 (baris 14)
- **Bukti:** A03.3 mewajibkan telemetri "deferred fill attempt" dan "one recorded skip/defer result per defined attempt policy" untuk fill OP2/OP3 setelah basket dibuat. `EntryAttempt` hanya berkunci `signal id`; tidak ada `basket_id`, `op_index`, atau `attempt_type` (OP1 market vs fill pending). Tidak ada definisi apakah satu baris dicatat per tick atau per keputusan [V: tidak ada pada A01/A03/protokol].
- **Dampak:** hasil MARGIN_LOW/SPREAD_WIDE untuk OP2/OP3 tidak punya tempat yang unik; volume baris bisa meledak bila dicatat per tick pada XAUUSD [I].
- **Koreksi minimal [U]:** tambahkan `basket_id`, `op_index`, `attempt_kind`, dan kebijakan pencatatan (per keputusan, bukan per tick) pada definisi kontrak; kebijakan retry tetap OPEN (TS-05/TS-06).
- **Persetujuan pemilik:** Tidak untuk kolom; ya untuk kebijakan retry.

#### AR-05 — Pemetaan token alasan belum memiliki inventaris dan tidak mencakup alasan baru
- **Klasifikasi:** [V] · **Keparahan:** Sedang · **Memblokir:** B4
- **Lokasi:** A01.4 (baris 44–46) dan disposisi L-11 (baris 66); A02.1 (baris 20: "Record cancellation reason separately from `WINDOW_EXPIRED`"); A02.2 (baris 24); ADR §3.3 (baris 66); `src/…/Core/Types.mqh` `RejectReason`
- **Bukti:** A01 menyatakan "token inventory must be reconciled against final enums" tetapi tidak menyertakannya. A02 mensyaratkan alasan pembatalan jendela yang terpisah dan perilaku blokir sentuhan >2, sedangkan taksonomi ADR §3.3 (21 token) tidak memuat token untuk keduanya. Enum saat ini memakai nama berbeda dari teks tetap (mis. `MODE_NONE_REASON`, `REJECT_GUARD_*`) [V: Types.mqh baris 15–23].
- **Dampak:** CSV bisa mencampur nama enum dan teks kontrak; token baru muncul tanpa versi skema (lihat CV-08).
- **Koreksi minimal [U]:** lampirkan tabel eksplisit `enum → token CSV` sebagai bagian A01 beserta token baru yang diusulkan, ditandai Proposed; tambahkan uji bahwa semua nilai enum terpetakan (sudah ada pada A01 acceptance 4).
- **Persetujuan pemilik:** Ya untuk token baru yang menambah taksonomi ADR §3.3.

#### AR-06 — Dokumen turunan menyatakan ulang istilah normatif tanpa jalur amandemen
- **Klasifikasi:** [V] · **Keparahan:** Tinggi · **Memblokir:** B0 (D-04), B7
- **Lokasi:** ADR-002 §8.4 (baris 252: `param_hash` = hash atas input yang dioptimasi + `constants_hash` + `ea_version` + `fractal_version`) vs `docs/coding/ADR-CODING-B0.md` §2.1 (baris 14: `param_hash` "must not include software version fields"); `docs/superpowers/specs/…design.md` §4 (baris 56–66: hanya A01–A04 + Governance)
- **Bukti:** Dua dokumen mendefinisikan `param_hash` secara berlawanan. ADR-CODING mengakuinya (baris 20: "reconcile ADR-002 and implementation together") namun design spec tidak mengalokasikan amandemen apa pun untuk ADR §7 (skema CSV: `entry_attempts`, `counterfactual_outcomes`, pemisahan alasan) maupun §8.4 (hash). ADR-002 §13 menyatakan: bila dokumen turunan konflik "hentikan implementasi terkait dan amandemen ADR-002 terlebih dahulu".
- **Dampak:** menurut aturan ADR sendiri, implementasi D-04 dan skema baru harus berhenti, tetapi tidak ada amandemen yang dapat membukanya.
- **Koreksi minimal [U]:** buat amandemen (mis. A05 untuk ADR §8.4 dan A06 untuk ADR §7) berstatus Proposed, dan tambahkan baris pada ADR §13.
- **Persetujuan pemilik:** Ya (mengubah definisi normatif).

---

## 3. Audit B — Temporal dan state machine

**Berkas:** ADR-002 §§4–6, A02/A03/A04, `docs/state-machine.md`

### 3.1 Pemeriksaan terhadap daftar periksa handoff §1.B

| Butir | Hasil | Catatan |
|---|---|---|
| Urutan T0–T6, pengindeksan bar close, validitas sinyal T5, retry | **SEBAGIAN** | A01.3 menutup tafsir `bar_time` dan waktu T5 (baris 35–42). Sisa: kebijakan retry dan basis RR (TS-05) |
| Urutan peristiwa H1/M30/M5 | **LULUS** | ADR §4 + A02.1 konsisten: pada close bersamaan T2 mengubah/membatalkan lebih dulu, T3 membuka jendela baru, T4 memproses bar. Tidak ditemukan kontradiksi |
| Identitas jendela, pembatalan, batas hitung, kedaluwarsa | **SEBAGIAN** | Identitas dan pembatalan jelas; **batas hitung OPEN** (TS-01) |
| Predikat geometri zona, touch, ranking/penghapusan, siklus lock INVALID | **GAGAL** | TS-02, TS-08; lock = G-11 OPEN |
| Siklus per-OP, agregasi basket, fill sebagian, fill dilewati, batal, penolakan broker, penutupan sebagian, cooldown | **GAGAL** | TS-03, TS-04, TS-06 |
| Cancel-before-fill dan guard tidak memblokir exit | **LULUS** | A03.3 (baris 28) dan A04.2 (baris 26) |
| Friday entry block dan flatten terpisah, snapshot konsisten | **SEBAGIAN** | Pemisahan jelas; waktu pembatalan pending ambigu (TS-07) |

### 3.2 Temuan

#### TS-01 — Batas hitung jendela konfirmasi tidak diputuskan dan tidak punya ID register
- **Klasifikasi:** [V] · **Keparahan:** Tinggi · **Memblokir:** B4
- **Lokasi:** A02.1 (baris 17); `strategy-decision-register.md` (tidak ada baris); `implementation-roadmap.md` B4 (baris 36)
- **Bukti (jejak tandingan, jam ilustrasi):** M30 menutup 10:30:00. Pada tick pertama bar M5 10:30, T3 membuka jendela lalu T4 memproses bar M5 [10:25, 10:30).
  - Konvensi X (bar M5 yang berbarengan dengan close M30 = hitungan 1): hitungan 12 = bar [11:20, 11:25); jendela berakhir 11:25.
  - Konvensi Y (bar M5 berikutnya = hitungan 1): hitungan 12 = bar [11:25, 11:30); jendela berakhir 11:30.
  - Pola yang terbentuk pada bar [11:25, 11:30) diterima di Y dan menjadi `WINDOW_EXPIRED` di X. Data G2 berbeda untuk strategi yang sama.
- **Perilaku yang diharapkan:** tidak dapat ditentukan dari aturan yang berlaku (ADR §5.3 langkah 2 dan §11 butir 2 hanya menyebut "12 bar M5").
- **Dampak implementasi:** dua implementor menghasilkan dataset yang tidak dapat digabung; tak ada ID register untuk keputusan ini (roadmap B4 hanya menyebutnya sebagai prasyarat).
- **Koreksi minimal [U]:** tambahkan entri register (usulan `G-14`) dan tulis contoh bernomor jam pada amandemen setelah diputuskan.
- **Persetujuan pemilik:** **Ya**.

#### TS-02 — Tabel transisi zona A02.3 tidak lengkap; satu pembacaan merusak Bounce
- **Klasifikasi:** [V] bagian ketidaklengkapan; [I] bagian dampak pembacaan · **Keparahan:** Tinggi · **Memblokir:** B3
- **Lokasi:** A02.3 (baris 28–49, tabel baris 39–47); ADR §5.1 (baris 109–117); rencana "Review Focus" (baris 29: "require a complete transition table before accepting")
- **Bukti:** Predikat yang didefinisikan: `inside`, `near_outside`, `far_outside`, `crossed_through`. Sel yang tidak punya baris: `TERTEMBUS` × `near_outside`; `TERTEMBUS` × `far_outside` pada sisi non-tembusan; `UTUH` × `far_outside` pada sisi asal. Baris "UTUH | far_outside opposite/invalidating direction or crossed_through → INVALID" memakai istilah yang A02 sendiri tandai sebagai keputusan pemilik (baris 49).
- **Jejak tandingan (angka ilustrasi, bukan nilai strategi):** zona resistance `[R_low, R_high]`, harga datang dari bawah, status UTUH. Bar H1 menyentuh zona lalu close **jauh di bawah** `R_low − b` (penolakan, yaitu Bounce yang berhasil). Close itu `far_outside` pada sisi asal. Bila "opposite" dibaca sebagai "kebalikan arah tembusan" (arah tembusan resistance = naik), maka close ke bawah adalah "opposite" dan zona menjadi **INVALID tepat ketika Bounce terbukti berhasil**. Bila dibaca lain, sel tersebut tidak punya baris. Dua pembacaan, keduanya bermasalah.
- **Perilaku yang diharapkan:** tidak dapat ditentukan dari aturan yang berlaku; ADR §5.1 baris 4 ("close kembali ke dalam atau ke sisi lawan") membawa ambiguitas yang sama.
- **Dampak implementasi:** ZoneEngine tidak dapat diimplementasikan secara deterministik; `zone_id` stabil tetapi status/mode (dan seluruh sinyal) berbeda antar tafsir.
- **Koreksi minimal [U]:** tabel lengkap (status × orientasi zona {support, resistance} × kelas close {inside, near_outside_origin, near_outside_breakout, far_outside_origin, far_outside_breakout}) dengan tepat satu hasil per sel dan setiap sel yang bergantung keputusan pemilik ditandai OPEN. Tambahkan uji tabel-driven yang menghitung semua sel.
- **Persetujuan pemilik:** **Ya** (arah/orientasi adalah keputusan strategi; usulan G-16).

#### TS-03 — Perilaku pending OP2/OP3 saat SL/TP/BE terkena tidak ditentukan; A03.4 bertentangan dengan ADR §5.4
- **Klasifikasi:** [V] bagian ketiadaan aturan; [I] bagian jejak · **Keparahan:** Tinggi · **Memblokir:** B6
- **Lokasi:** ADR §5.4 (baris 135: "State bisa melompat ke CLOSED dari state mana pun karena SL atau flatten"; baris 141–150 tabel pembatalan pending); A03.3 tabel (baris 30–38); A03.4 (baris 47: "A basket is CLOSED only when no OP remains open and no pending OP remains")
- **Bukti:** Tabel pembatalan pending ADR §5.4 (6 baris) dan tabel A03.3 (7 baris) tidak memuat baris untuk "SL basket terkena", "TP penuh", atau "BE ditutup". A03.4 menyatakan basket CLOSED hanya saat tidak ada pending tersisa; ADR §5.4 menyatakan basket dapat melompat ke CLOSED karena SL.
- **Jejak tandingan (ilustrasi):** OP1 terisi (market), OP2/OP3 pending virtual, satu SL bersama. Harga bergerak cepat melewati SL tanpa tick di level pending; broker menutup OP1 di SL. OP2/OP3 tetap `PENDING` (tak ada aturan yang membatalkannya), basket tidak CLOSED menurut A03.4, cooldown tidak mulai. Tick berikutnya harga kembali menyentuh level OP2; zona masih UTUH; RiskGate menyetujui; **eksposur baru terbuka setelah SL basket terkena**, padahal "satu SL bersama" berarti basket sudah berakhir.
- **Perilaku yang diharapkan:** tidak dapat ditentukan dari aturan yang berlaku.
- **Dampak implementasi:** risiko eksposur yatim setelah stop-out; invarian 6 ADR §10 (satu SL bersama) kehilangan makna bila fill terjadi setelah SL itu terkena; G3 mencampur basket.
- **Koreksi minimal [U]:** tambahkan baris pada kedua tabel untuk setiap peristiwa terminal (SL, TP penuh, BE, flatten) dengan perilaku pending eksplisit; sesuaikan definisi CLOSED. Isi keputusan = milik pemilik.
- **Persetujuan pemilik:** **Ya** (usulan G-19).

#### TS-04 — Tidak ada state/representasi fill sebagian, penutupan sebagian, dan kebijakan penolakan broker
- **Klasifikasi:** [V] · **Keparahan:** Sedang · **Memblokir:** B6
- **Lokasi:** A03.2 (baris 22), A03.3 (baris 38, 40); handoff §1.B butir 4
- **Bukti:** Siklus per-OP: `NOT_PLANNED, PENDING, FILL_REQUESTED, OPEN, CANCELLED, SKIPPED, CLOSED, REJECTED`. Tidak ada keadaan atau field untuk volume terisi < volume diminta atau penutupan volume sebagian. `REJECTED` didefinisikan tetapi baris "Broker rejection" menyatakan retry/cancel "only per an explicit retry policy" yang tidak ada (tidak ada ID register).
- **Dampak implementasi:** `risk_realized_pct` (GateDecision) tidak dapat konsisten dengan lot yang benar-benar terisi; basket dapat berada dalam keadaan yang tidak terwakili.
- **Koreksi minimal [U]:** tambahkan `filled_volume`/`remaining_volume` per OP dan keputusan eksplisit untuk fill sebagian; daftarkan kebijakan retry/penolakan di register.
- **Persetujuan pemilik:** Ya untuk kebijakan (usulan G-20); tidak untuk field.

#### TS-05 — Kebijakan retry T5 dan basis RR tidak ditentukan
- **Klasifikasi:** [V] bagian ketiadaan aturan; [I] bagian jejak · **Keparahan:** Sedang · **Memblokir:** B4 (SIGNAL_ONLY), B6
- **Lokasi:** A01.3 (baris 41: retry "only if the retry policy is explicitly retained"); ADR §4 pseudo-code TryOpen (baris 96–101)
- **Bukti:** A01.3 mengakui ADR menyiratkan retry sampai bar kedaluwarsa tetapi tidak memutuskannya. Tidak ada aturan apakah `RR`/`TradePlan` dihitung ulang pada setiap retry atau dibekukan saat sinyal dibentuk.
- **Jejak tandingan (ilustrasi):** sinyal diterima dengan `RR_plan ≥ MinRR`. Di dalam bar validitas, `SPREAD_WIDE` menunda entri; pada tick ke-n harga sudah bergerak mendekati TP. Entri market sekarang memberi RR nyata lebih kecil dari `MinRR` sementara RR rencana masih lolos (atau sebaliknya).
- **Dampak implementasi:** hasil G2/G3 bergantung pada tafsir; jumlah baris `entry_attempts` bergantung pada kebijakan retry.
- **Tambahan [I] (rendah):** syarat `bar_time + PeriodSeconds(M5)` (A01.3 baris 39) tidak menjelaskan celah bar pada jeda sesi/akhir pekan; dalam kasus itu kesetaraan tak terpenuhi dan sinyal kedaluwarsa, yang konservatif tetapi harus ditulis eksplisit.
- **Koreksi minimal [U]:** putuskan satu: RR dibekukan pada sinyal, atau dihitung ulang tiap percobaan; tulis kebijakan retry maupun kedaluwarsa pada celah bar.
- **Persetujuan pemilik:** **Ya** (usulan G-15).

#### TS-06 — Semantik "lewati" (SPREAD/MARGIN) dan titik mulai cooldown tidak ditentukan
- **Klasifikasi:** [V] · **Keparahan:** Sedang · **Memblokir:** B5/B6
- **Lokasi:** A03.3 (baris 36–37, 40); A03.4 (baris 48); ADR §5.5 (baris 162–163); ADR §5.4 (baris 135)
- **Bukti:** A03 mengakui bahwa perbedaan "skip this tick" vs `SKIPPED` terminal "must be specified" dan bahwa titik mulai cooldown "keep OPEN". Tak satu pun memiliki ID register.
- **Dampak implementasi:** OP3 yang dilewati karena margin dapat menjadi pending yang tak pernah terisi namun menahan basket tetap aktif (A03.4) — berinteraksi langsung dengan TS-03; cooldown (jeda 6 bar M5) tidak dapat dimulai secara deterministik.
- **Koreksi minimal [U]:** daftarkan keputusan; sampai diputuskan, B6 diblokir.
- **Persetujuan pemilik:** **Ya** (usulan G-19, G-20).

#### TS-07 — Pemisahan Friday: waktu pembatalan pending, parameterisasi offset, dan basis kerugian flatten harian
- **Klasifikasi:** [V] · **Keparahan:** Sedang · **Memblokir:** B5
- **Lokasi:** ADR §5.5 baris FRIDAY_CLOSE (baris 159: pending "batal"); A04.2 (baris 23–26); A03.3 tabel (baris 35); A04 acceptance 4 (baris 40: "configured broker-close offset")
- **Bukti:** (a) Sebelum pemisahan, FRIDAY_CLOSE membatalkan pending. Setelah pemisahan, `FRIDAY_ENTRY_BLOCK` hanya "blocks new entry and pending fill" (A04.2 baris 23); pembatalan pending kini hanya disebut pada "Friday flatten time" (A03.3 baris 35). Pending dapat tetap hidup tetapi terblokir dari 19:00 GMT sampai waktu flatten; ini mengubah perilaku dari teks ADR §5.5 tanpa diumumkan. (b) A04 menyebut offset sebagai "configured", sedangkan ADR memuatnya (60 menit) sebagai aturan tetap; tidak jelas apakah ia input, konstanta terkunci, dan masuk `constants_hash`. (c) ADR §5.5 baris 158 "tutup OP yang rugi" tidak menentukan basis rugi (floating P/L per OP terhadap harga entri, atau terhadap basis lain).
- **Dampak implementasi:** perbedaan perilaku Jumat antar implementor; offset yang dapat dikonfigurasi menambah permukaan optimasi tak terkontrol.
- **Koreksi minimal [U]:** tulis waktu pembatalan pending untuk Friday; klasifikasikan offset sebagai konstanta terkunci; definisikan basis rugi flatten.
- **Persetujuan pemilik:** **Ya** (perilaku Jumat; usulan G-21).

#### TS-08 — Ranking "4 zona terdekat" dan konflik "zona terdekat" tanpa metrik jarak
- **Klasifikasi:** [V] · **Keparahan:** Sedang · **Memblokir:** B3, B4
- **Lokasi:** ADR §5.1 (baris 111, 117), §5.3 langkah 5 (baris 129), §5.6 (baris 173); `strategy-decision-register.md` G-10 (hanya retensi counter)
- **Bukti:** "terdekat" tidak didefinisikan: terhadap harga apa (bid/ask/close), ke tepi atau tengah zona, dan dalam satuan apa. Tidak ada ID register.
- **Dampak implementasi:** zona mana yang masuk empat teratas dan zona mana yang menang dalam konflik berbeda antar implementor; `CONFLICT_FARTHER_ZONE` tidak dapat diuji.
- **Koreksi minimal [U]:** daftarkan (usulan G-16 bagian ranking).
- **Persetujuan pemilik:** **Ya**.

---

## 4. Audit C — Risiko dan batas keputusan strategi

**Berkas:** ADR-002 §§5–6, A04, `strategy-decision-register.md`, `open-items.md`

### 4.1 Pemeriksaan terhadap handoff §1.C

| Butir | Hasil | Bukti |
|---|---|---|
| Tabel DD punya satu pemilik normatif; tidak ada ambang/histeresis rekaan | **LULUS bersyarat** | A04.1 (baris 13–17) benar; tidak ada ambang yang dikarang. Syarat: rujukan melingkar lama masih ada pada ADR §6.1 baris 181 dan `parameters.md` baris 31 sampai amandemen di-incorporate [V] |
| Snapshot risiko, daily lock, puncak ekuitas, deposit/penarikan koheren | **SEBAGIAN** | Snapshot koheren (ADR §6.2). Deposit/penarikan hanya dicakup untuk puncak ekuitas (G-09), bukan untuk ekuitas awal hari (RS-03) |
| G-01…G-12 tetap OPEN tanpa bukti keputusan pemilik | **LULUS** | Register baris 15–26 semuanya OPEN; `open-items.md` baris 7 menegaskan; tidak ada bukti keputusan pemilik di repo [V] |
| Kebutuhan implementasi yang bergantung item OPEN diblokir dengan benar | **GAGAL sebagian** | RS-02, RS-04 |
| RiskGate mencakup eksposur baru/fill, bukan exit protektif | **LULUS** | A01.1 baris 19, A04.2 baris 26, ADR §10 invarian 9 |

### 4.2 Temuan

#### RS-01 — Ambang DD dan histeresis tidak punya ID register; status histeresis 1% ambigu
- **Klasifikasi:** [V] · **Keparahan:** Tinggi · **Memblokir:** B5
- **Lokasi:** ADR §6.1 (baris 181); `parameters.md` (baris 31); A04.1 (baris 16–17); register (tidak ada baris); roadmap B5 (baris 40: "approved DD thresholds/hysteresis")
- **Bukti:** ADR §6.1 menyatakan histeresis "naik satu tingkat setelah DD turun 1% di bawah batas tier itu", sedangkan A04.1 memperlakukan "hysteresis values" sebagai belum disetujui. Tidak ada baris register untuk ambang tier maupun histeresis; G-09 hanya mencakup perlakuan puncak ekuitas. Roadmap B5 menjadikannya prasyarat tanpa ID.
- **Dampak implementasi:** EquityGuard tidak dapat diimplementasikan; tidak jelas apakah "1%" adalah teks Proposed yang menunggu persetujuan atau nilai yang harus dianggap OPEN.
- **Koreksi minimal [U]:** tambahkan entri register (usulan `G-13`) mencakup ambang tier, definisi batas (≥ atau >), dan status "1%" pada ADR §6.1.
- **Persetujuan pemilik:** **Ya**.

#### RS-02 — Keputusan pemilik yang dibutuhkan B1–B8 tetapi tidak ada di register
- **Klasifikasi:** [V] bagian "tidak ada di register"; [I] bagian pengelompokan · **Keparahan:** Tinggi · **Memblokir:** sesuai tabel §6.3
- **Lokasi:** handoff §3 baris 118 ("Any additional unresolved numeric or formula policy … must be added to the register"); `strategy-decision-register.md` baris 13–26
- **Bukti:** Amandemen dan dokumen coding/evaluasi sendiri menyatakan OPEN untuk sedikitnya: batas hitung jendela (A02.1), sentuhan pada bar pembuat pivot (A02.2), orientasi/arah zona (A02.3), perilaku pending saat peristiwa terminal (TS-03), semantik lewati/retry/penolakan broker (A03.3), titik mulai cooldown (A03.4), kebijakan retry T5 (A01.3), sumber waktu tutup pasar Jumat (A04.2), kebijakan presisi hash (ADR-CODING §2.2), konvensi counterfactual (protokol §3), ambang evaluasi (protokol baris 99), kebijakan embargo/reset state (manifest §7). Tidak satu pun punya baris di register.
- **Dampak implementasi:** pemblokiran batch tidak dapat dilacak; keputusan tak terdokumentasi mudah terisi default tersirat.
- **Koreksi minimal [U]:** tambahkan entri register (lihat §6.3) tanpa mengusulkan nilai.
- **Persetujuan pemilik:** Ya untuk keputusan; tidak untuk penambahan baris.

#### RS-03 — Cakupan G-09 terlalu sempit
- **Klasifikasi:** [I] · **Keparahan:** Sedang · **Memblokir:** B5
- **Lokasi:** G-09 (register baris 23); ADR §6.1 (puncak), §6 (ekuitas awal hari untuk DAILY_LOCK)
- **Bukti:** G-09 hanya "Equity peak treatment of deposits, withdrawals, credits and balance adjustments". `DAILY_LOCK` memakai ekuitas awal hari dan ekuitas sekarang termasuk floating (ADR §6); setoran/penarikan di tengah hari mengubah selisih tanpa perdagangan. Batas "mencapai 5%" (≥ atau >) juga tidak ditegaskan.
- **Dampak:** penguncian harian dapat terpicu atau terlewat karena arus kas non-trading.
- **Koreksi minimal [U]:** perluas lingkup G-09 mencakup ekuitas awal hari dan batas pembanding.
- **Persetujuan pemilik:** Ya.

#### RS-04 — Prasyarat roadmap tidak lengkap
- **Klasifikasi:** [V] · **Keparahan:** Tinggi · **Memblokir:** B4, B5, B7
- **Lokasi:** `docs/coding/implementation-roadmap.md` B4 (baris 36), B5 (baris 40), B7 (baris 48)
- **Bukti:** B4 tidak mencantumkan **G-04** (TP/BE/R) padahal A01.1 membuat `TradePlan` (RR) bagian dari sinyal dan counterfactual membutuhkan R hipotetis; A01 baris 18 sendiri menyatakan kalkulasi TradePlanner "not implementation-ready" sampai rumus disetujui. B5 menyebut "approved DD thresholds/hysteresis" tanpa ID (RS-01). B7 mensyaratkan "frozen CSV schema" tetapi tidak mencantumkan **G-08** (`tolerance_used`, ADR §7.3 dan register baris 22: "before schema freeze") maupun **G-12**.
- **Dampak implementasi:** B4 dapat dimulai sementara RR/counterfactual tak dapat dihitung; B7 dapat membekukan skema dengan kolom yang masih OPEN.
- **Koreksi minimal [U]:** tambahkan G-04 (dan G-01) pada B4; G-08 dan G-12 pada B7; rujukan ID baru untuk B5.
- **Persetujuan pemilik:** Tidak (koreksi prasyarat).

#### RS-05 — Struktur register tidak memenuhi spesifikasi design spec; rujukan sumber G-07 keliru
- **Klasifikasi:** [V] · **Keparahan:** Sedang · **Memblokir:** —
- **Lokasi:** design spec §5 (baris 70); register tabel (baris 13), baris G-07 (baris 21)
- **Bukti:** Design spec mensyaratkan per item: pertanyaan, batch terdampak, bukti, alternatif, **pemilik keputusan**, status, **tanggal persetujuan**, **rujukan incorporation ADR-002**. Kolom register: ID, keputusan, area terdampak, sumber/dampak, status. Kolom pemilik, tanggal, rujukan ADR, batch, alternatif tidak ada. Baris G-07 menyebut sumber "D-02/D-03"; D-02 dan D-03 adalah presisi dan cakupan konstanta (ADR-CODING §9), bukan `request_hash`.
- **Koreksi minimal [U]:** lengkapi kolom; perbaiki rujukan G-07.
- **Persetujuan pemilik:** Tidak.

---

## 5. Audit D — CSV, dataset, dan anti-overfitting

**Berkas:** `docs/csv-schema.md`, `docs/evaluation/*`, ADR-002 §§7–8

### 5.1 Pemeriksaan terhadap handoff §1.D

| Butir | Hasil | Catatan |
|---|---|---|
| Penolakan sinyal oleh strategi dan percobaan entri tidak dicampur | **LULUS bersyarat** | A01.2 + protokol §2; kunci per-OP belum ada (AR-04) |
| Counterfactual berlabel hipotetis, tersensor, tidak dihitung sebagai trade | **LULUS bersyarat** | Protokol §3 baris 35; tetapi tidak ada konvensi yang diputuskan dan keluarga file "opsional" (CV-01) |
| Provenance run dan dimensi kompatibilitas cukup untuk mencegah pooling tak kompatibel | **SEBAGIAN** | CV-04, CV-05, CV-06 |
| Split beku sebelum tuning; label forward tidak bocor lintas batas; holdout sekali pakai | **SEBAGIAN** | CV-02, CV-03 |
| Jumlah percobaan mencakup yang dibuang/gagal dan bukan dari hash unik | **LULUS bersyarat** | Trial ledger §3 baris 28–31; celah pass optimizer (CV-07) |
| Denominator sampel OP vs basket eksplisit | **LULUS bersyarat** | Protokol §5 baris 49–56; unit seleksi = G-12 OPEN |
| Logging tetap pasif | **LULUS bersyarat** | Protokol §1 baris 9; belum ada uji diferensial (CV-09) |

### 5.2 Matriks lulus/gagal O-01…O-14

Skala: **PASS** = kontrol terspesifikasi, dapat diuji, tanpa ketergantungan terbuka · **PASS\*** = PASS dengan syarat implementasi · **PARTIAL** = kontrol ada namun ada celah spesifikasi · **BLOCKED** = bergantung keputusan OPEN tanpa ID register · **FAIL** = kontrol bertentangan atau mustahil sebagaimana ditulis.

| ID | Kontrol (protokol baris 84–97) | Verdict | Celah utama | Temuan |
|---|---|---|---|---|
| O-01 | Counterfactual pasif | **PARTIAL** | Keluarga file "opsional" (baris 19); konvensi (horizon, sisi harga, exit hipotetis, penyebut R) tidak diputuskan dan tanpa ID register; siapa yang menghitung (EA atau Python) tak ditentukan; ketergantungan G-04 | CV-01, CV-09 |
| O-02 | Trial ledger pra-registrasi | **PARTIAL** | Pass optimizer MT5 tak dapat "didaftarkan sebelum eksekusi"; ledger tidak menyimpan vektor parameter penuh | CV-07 |
| O-03 | Split beku, holdout tersegel | **PARTIAL** | Urutan melingkar; "tersegel" hanya prosedural; backtest akseptansi B3–B6 tak diberi periode | CV-02, CV-03 |
| O-04 | OP vs basket, unit independen | **BLOCKED** | G-12; ketergantungan klaster zona/hari tidak dibahas; daya statistik holdout/forward tidak dibahas | G-12 |
| O-05 | Kunci kompatibilitas | **PARTIAL** | Tiga definisi berbeda; `ea_version` pada kunci bertentangan dengan ADR §8.4 | CV-04 |
| O-06 | Bekukan konstanta sebelum dataset pertama | **BLOCKED** | Konstanta perilaku masih OPEN (DD, sesi, spread/margin, bobot, zona); tidak ada uji bahwa setiap `#define` terklasifikasi | BC-02 |
| O-07 | Tetangga dan stabilitas pra-deklarasi | **BLOCKED** | X/Y OPEN dan tanpa ID register | RS-02 |
| O-08 | R per basket, mode risiko, ketidakpastian | **FAIL** (sebagaimana ditulis) | "Research risk mode" tidak terdefinisi di ADR/A04/kode; metode inferensi OPEN | CV-06 |
| O-09 | Purge/embargo, state carry-over | **BLOCKED** | Durasi embargo dan kebijakan reset OPEN; tanpa ID register | RS-02 |
| O-10 | Stres spread/slippage/komisi | **BLOCKED** | Besaran OPEN; cara menerapkan stres di tester tak ditentukan | RS-02 |
| O-11 | Deskriptor rezim | **BLOCKED** | Definisi fitur dan batas konsentrasi OPEN | RS-02 |
| O-12 | Identitas berkas berita (SHA-256, sumber, versi) | **PASS\*** | Syarat: EA harus mampu menghitung SHA-256 berkas berita saat init (dapat dilakukan dengan `FileOpen` + `CryptEncode`; belum terspesifikasi pada coding) | — |
| O-13 | Rencana analisis beku dan di-hash | **PASS\*** | Syarat: templat/isi minimum rencana analisis (baris 54 daftar sudah ada) | — |
| O-14 | `run_key` deterministik, tolak duplikat | **PARTIAL** | Serialisasi kanonik dan hubungan dengan `run_fingerprint`/kunci kompatibilitas tak didefinisikan | CV-04 |

**Hasil:** PASS 0 · PASS\* 2 · PARTIAL 5 · BLOCKED 6 · FAIL 1. Tak ada kontrol yang membuktikan dirinya tanpa syarat.

### 5.3 Jejak tandingan yang diminta handoff

**Kebocoran.** Sinyal terakhir pada jendela OOS pada `t_end − 1 bar` diberi label hasil hipotetis dengan horizon *H* bar ke depan. Harga yang dipakai untuk label itu berasal dari bar yang sudah berada di periode holdout. Protokol §4 mewajibkan purge/embargo "at least as long as the maximum outcome horizon" tetapi horizon belum diputuskan (CV-01), sehingga embargo tidak dapat dihitung dan dataset tidak dapat disertifikasi bebas bocor (dikonfirmasi manifest §7 baris 85). Kebocoran kedua: satu run kontinu membawa tier pengali DD dan puncak ekuitas dari IS ke awal holdout; kondisi awal holdout bergantung kinerja IS (protokol O-09: "state carry-over explicitly" tanpa kebijakan).

**Counterfactual.** Sinyal ditolak `BASKET_ACTIVE` pada 10:05 karena basket terbuka sejak 09:50. Counterfactual menghitung R hipotetis seolah-olah sinyal itu bisa diambil. Padahal ia tidak independen dari basket aktif dan tidak dapat dieksekusi bersamaan. Bila dimasukkan ke "presisi per bucket skor" tanpa aturan pembobotan/pengecualian, bucket menaksir presisi untuk transaksi yang strategi tidak pernah dapat ambil. Protokol baris 33 hanya meminta konteks dicatat, bukan aturan agregasi (OPEN).

**Akuntansi percobaan.** Satu pekerjaan optimasi MT5 (mode genetik) menghasilkan ribuan pass dalam satu `job`. Ledger mensyaratkan "register a trial before execution" (§3 baris 27) per kandidat, yang mustahil untuk pass yang dipilih oleh algoritma optimizer. Bila hanya `job` yang didaftarkan, `n_trials = 1`; bila hanya pass yang diekspor yang dihitung, `n_trials` terpotong. Kebijakan tidak ada (CV-07).

### 5.4 Temuan

#### CV-01 — Counterfactual "opsional" dan semua konvensinya belum diputuskan
- **Klasifikasi:** [V] · **Keparahan:** Tinggi · **Memblokir:** seleksi T2 (B7/B8); B4 untuk kolom
- **Lokasi:** `csv-evaluation-protocol.md` §2 (baris 19: "optional passive outcomes"), §3 (baris 24–35), tabel O-01 (baris 84); ADR-002 §7.2 butir 4 (baris 207: "ambang bisa dievaluasi ulang offline tanpa menjalankan ulang"), §8.2
- **Bukti:** ADR mengandalkan data sinyal ber-skor di atas `log_floor` untuk mengevaluasi ulang ambang secara offline. Satu-satunya jalur memperoleh hasil untuk sinyal yang tidak diperdagangkan adalah counterfactual, yang diberi status opsional. Tujuh deklarasi yang diwajibkan §3 (horizon, seri harga, entri hipotetis, jendela MFE/MAE, aturan exit, penyebut R, sensor) semuanya OPEN dan tanpa ID register. Tak ada aturan yang memblokir seleksi T2 bila counterfactual tidak ada.
- **Dampak:** tanpanya, presisi per bucket skor hanya dapat dihitung dari sinyal yang lolos ambang pada run itu (terseleksi). Ambang akan disetel dari sampel bias.
- **Koreksi minimal [U]:** (a) tetapkan bahwa tahap T2 tidak boleh dimulai tanpa counterfactual yang spesifikasinya disetujui; (b) daftarkan konvensi di register (usulan `G-23`); (c) tentukan pelaku komputasi (offline dari bar terekspor atau modul pasif di EA).
- **Persetujuan pemilik:** **Ya**.

#### CV-02 — Urutan pembekuan split melingkar
- **Klasifikasi:** [V] bagian ketentuan; [I] bagian kesimpulan kontradiksi · **Keparahan:** Tinggi · **Memblokir:** B7
- **Lokasi:** `dataset-manifest-spec.md` §2 (baris 19: tanggal mulai/akhir "Actual covered interval, not intended interval"), §3 (baris 36–46: split merujuk `dataset_id` dan checksum manifest sumber, status FROZEN sebelum percobaan pertama); `csv-evaluation-protocol.md` §4 (baris 39)
- **Bukti:** Split harus beku "before any parameter search". Split merujuk manifest dataset yang memuat `source_run_ids` dan interval aktual, yang hanya diketahui setelah run dieksekusi. Bila run penyetelan termasuk dalam `source_run_ids`, split tidak dapat dibekukan lebih dulu; bila tidak, manifest tidak dapat memuat interval aktual dataset penyetelan.
- **Dampak:** auditor tidak dapat memverifikasi "split beku sebelum tuning" karena aturan tidak dapat dipenuhi secara harfiah.
- **Koreksi minimal [U]:** dua fase: (1) *inventaris riwayat* (ketersediaan data per simbol/sumber, tanpa hasil EA) beku bersama split sebelum percobaan; (2) manifest run diterbitkan kemudian dan harus tunduk pada split itu.
- **Persetujuan pemilik:** Tidak (proses), tetapi disarankan disetujui bersama protokol.

#### CV-03 — Holdout "tersegel" hanya secara prosedural; periode backtest akseptansi B3–B6 tidak diatur
- **Klasifikasi:** [V] bagian ketiadaan aturan; [I] bagian dampak · **Keparahan:** Tinggi · **Memblokir:** B3–B8
- **Lokasi:** protokol §4 (baris 42–43); tabel O-03 (baris 86); ADR-002 §9 B4 (baris 262: "backtest 12 bulan") dan B6 (baris 264: "0 pelanggaran invariant di backtest 12 bulan"); `tests/tester/README.md`
- **Bukti:** Protokol hanya menyatakan holdout "remains sealed" dan "holdout access control … require independent verification" (O-03 baris 86). Tidak ada ketentuan bahwa backtest penyetelan berhenti sebelum holdout, atau bahwa holdout dijalankan sebagai run terpisah. Kriteria selesai B4/B6 dalam ADR memerlukan backtest 12 bulan tanpa menyebut apakah memasukkan periode holdout. "Tiga bulan terakhir" (ADR §8.3) juga bergeser bila dataset diperpanjang.
- **Dampak:** CSV periode holdout hadir dalam berkas yang sama dengan data penyetelan dan dapat dilihat selama pengembangan B3–B6.
- **Koreksi minimal [U]:** (a) split menyebut tanggal absolut holdout; (b) semua run pengembangan dan akseptansi memakai periode di luar holdout, kecuali run holdout tunggal; (c) dataset pengembangan diberi label "tidak layak seleksi".
- **Persetujuan pemilik:** Ya (usulan `G-26`).

#### CV-04 — Tiga definisi kunci kompatibilitas dan tiga identitas komposit tanpa hierarki
- **Klasifikasi:** [V] · **Keparahan:** Sedang · **Memblokir:** B7
- **Lokasi:** `csv-evaluation-protocol.md` baris 45 dan baris 88; `dataset-manifest-spec.md` §4 (baris 52); `ADR-CODING-B0.md` §2.1 (`run_fingerprint`, baris 17); manifest §8 / ledger §6 (`run_key`); ADR-002 §8.4
- **Bukti:** Daftar dimensi berbeda: protokol baris 45 (logic/constants, spesifikasi instrumen, model tester, sumber history, spread, akun/risiko); protokol O-05 (menambah berkas berita, deposit, leverage); manifest §4 (menambah biaya transaksi, fractal, interpretasi skema, dan EA version). Identitas berkas berita ada pada O-05 dan manifest §6 tetapi tidak pada manifest §4. Manifest §4 memasukkan *EA version* dalam kompatibilitas, padahal ADR §8.4 baris 249 menyatakan perubahan patch (tambah kolom log) menjadikan data lama "valid". Tiga identitas (`run_fingerprint`, kunci kompatibilitas, `run_key`) tumpang tindih tanpa definisi hubungan.
- **Dampak:** pooling akan berbeda tergantung dokumen yang dibaca; bump patch memecah dataset.
- **Koreksi minimal [U]:** satu definisi kunci kompatibilitas (daftar dimensi bernomor) pada satu dokumen, dirujuk dari yang lain; definisikan `run_fingerprint ⊂ run_key` atau hubungan yang dipilih; tentukan apakah versi patch masuk.
- **Persetujuan pemilik:** Ya untuk aturan pooling versi (menyentuh ADR §8.4).

#### CV-05 — Granularitas manifest dataset (satu `param_hash` per dataset?)
- **Klasifikasi:** [V] · **Keparahan:** Sedang · **Memblokir:** B7
- **Lokasi:** `dataset-manifest-spec.md` baris 28 (`param_hash / logic_hash / constants_hash`) dan baris 17 (`source_run_ids` jamak), §6 (baris 77: `run_key` per run)
- **Bukti:** Satu dataset berisi banyak run dengan `param_hash` berbeda (menyapu parameter), tetapi field berada pada tingkat dataset dalam bentuk tunggal. `logic_hash`/`constants_hash` seharusnya seragam, `param_hash` tidak.
- **Koreksi minimal [U]:** pisahkan tabel `runs` (satu baris per run, memuat param/run_key/mode/interval aktual) dari header dataset (identitas yang harus seragam).
- **Persetujuan pemilik:** Tidak.

#### CV-06 — "Research risk mode" tidak terdefinisi dan mengubah perilaku risiko
- **Klasifikasi:** [V] · **Keparahan:** Tinggi · **Memblokir:** B5, B7, B8
- **Lokasi:** `csv-evaluation-protocol.md` tabel O-08 (baris 91: "fixed-risk research comparison from production-risk validation"); `dataset-manifest-spec.md` baris 26 dan §6 baris 73–74
- **Bukti:** Pencarian `fixed-risk|risk mode|risk_mode` pada ADR-002, `docs/amendments`, dan `src/` tidak menghasilkan baris [V: grep]. `Inputs.mqh` tidak memuat input semacam itu. Pengali tier DD (A04) adalah bagian perilaku strategi (ADR §6.2).
- **Dampak:** metrik "R per basket" dan DD pada mode riset tidak dapat dihasilkan; bila diimplementasikan, ia adalah perilaku baru yang harus diamandemen, di-hash, dan disetujui.
- **Koreksi minimal [U]:** putuskan apakah mode tersebut ada; bila ya, amandemen A04 (definisi, hash, penandaan di manifest); bila tidak, hapus dari protokol dan definisikan cara memperoleh ukuran R yang tidak terdistorsi pengali (mis. normalisasi offline dari kolom yang dicatat).
- **Persetujuan pemilik:** **Ya** (usulan `G-24`).

#### CV-07 — Akuntansi percobaan: pass optimizer MT5 dan vektor parameter penuh
- **Klasifikasi:** [I] (bagian optimizer); [V] (bagian field) · **Keparahan:** Sedang · **Memblokir:** B8
- **Lokasi:** `trial-ledger-spec.md` §2 (baris 10–23) dan §3 (baris 27); protokol O-02/O-03 (baris 85–86)
- **Bukti:** Ledger mencatat `parameter diff` dan `param_hash` tetapi tidak memuat vektor parameter penuh; `run_key` (ledger §6) membutuhkan parameter penuh. Aturan "register a trial before execution" tidak berlaku untuk kandidat yang dibangkitkan algoritma optimizer MT5. Protokol meminta flag `MQL_OPTIMIZATION/FORWARD/VISUAL` dicatat tetapi tidak menentukan perlakuan hitungan.
- **Koreksi minimal [U]:** tambahkan `param_exact` ke ledger; definisikan unit pendaftaran untuk pekerjaan optimasi (ruang pencarian yang dideklarasikan + jumlah pass aktual sebagai `n_trials`, termasuk yang tidak diekspor); atau larang optimizer MT5 untuk seleksi dan hanya pakai penyapuan terdaftar.
- **Persetujuan pemilik:** Ya (usulan `G-27`).

#### CV-08 — Skema CSV: tidak ada kontrak kolom, tidak ada deklarasi versi major
- **Klasifikasi:** [V] · **Keparahan:** Sedang · **Memblokir:** B7
- **Lokasi:** `docs/csv-schema.md` (tidak berubah sejak `45ac0cb`; baris 25 dan 36 masih mendefinisikan `reject_reason` tunggal dengan taksonomi ADR §3.3); A01.2; protokol §2; ADR-002 §7.2 butir 2 (baris 205) dan §8.4 (baris 250: "Ubah arti atau hapus kolom" → skema major)
- **Bukti:** `entry_attempts`, `counterfactual_outcomes`, `trial_ledger` hanya disebut pada tingkat keluarga; tidak ada daftar kolom, tipe, atau `schema_version`. Memindahkan alasan `GUARD_*`, `LOT_BELOW_MIN`, dan `SIGNAL_EXPIRED` keluar dari `signals` mengubah **arti** kolom `reject_reason`, yang menurut ADR §7.2 butir 2 dan §8.4 baris 250 adalah perubahan **major**; ini tidak diumumkan.
- **Koreksi minimal [U]:** lampirkan kontrak kolom per keluarga dan nyatakan versi major baru untuk `signals`; tandai `csv-schema.md` "akan digantikan" sampai di-incorporate.
- **Persetujuan pemilik:** Ya (perubahan skema normatif).

#### CV-09 — Pasivitas logging belum dapat diuji
- **Klasifikasi:** [U] · **Keparahan:** Rendah · **Memblokir:** —
- **Lokasi:** protokol §1 (baris 9), §3; ADR-002 §1 prinsip 6, §10 invarian 10
- **Bukti:** Prinsip pasif dinyatakan berulang tetapi tidak ada kriteria uji. Counterfactual yang dihitung di dalam EA memerlukan penyangga bar masa depan (state tambahan) dan flush saat `OnDeinit`.
- **Koreksi minimal [U]:** tambahkan uji diferensial: run yang sama dengan logging penuh dan minimal harus menghasilkan urutan keputusan (sinyal, basket, order) identik bit-per-bit.
- **Persetujuan pemilik:** Tidak.

---

## 6. Keputusan pemilik yang dibutuhkan sebelum B1–B8

Hanya **pertanyaan**; auditor tidak mengusulkan nilai atau default (handoff §3).

### 6.1 Kondisi register saat ini

G-01…G-12 seluruhnya OPEN dan tetap OPEN (benar). Tidak ada bukti keputusan pemilik pada repo.

### 6.2 Usulan entri register tambahan (ID sementara) [U]

| ID sementara | Pertanyaan yang harus diputuskan pemilik | Sumber | Batch |
|---|---|---|---|
| G-13 | Ambang tier DD (DD → pengali), definisi batas (≥/>), semantik histeresis, dan status nilai "1%" pada ADR §6.1 | ADR §6.1; A04.1; RS-01 | B5 |
| G-14 | Konvensi hitungan jendela konfirmasi 12 bar M5 (bar mana = hitungan 1) dan peristiwa pembuka | A02.1; TS-01 | B4 |
| G-15 | Kebijakan retry T5; apakah RR/TradePlan dibekukan atau dihitung ulang tiap percobaan; perlakuan celah bar | A01.3; TS-05 | B4/B6 |
| G-16 | Orientasi zona (support/resistance), arah tembusan vs sisi invalidasi, `crossed_through`; metrik jarak untuk "4 terdekat" dan "zona terdekat" | A02.3; TS-02; TS-08 | B3 |
| G-17 | Apakah sentuhan pada bar pembuat pivot dihitung; definisi predikat sentuhan | A02.2 baris 26 | B3 |
| G-18 | Definisi numerik pola M5 (pin bar, engulfing, break minor structure) | ADR §5.3 langkah 3 | B4 |
| G-19 | Perilaku pending pada peristiwa terminal (SL, TP penuh, BE, flatten); definisi basket CLOSED; peristiwa awal cooldown | TS-03; A03.4 | B6 |
| G-20 | Semantik "lewati" SPREAD/MARGIN (per tick vs terminal); kebijakan retry/penolakan broker/fill sebagian | A03.3; TS-04; TS-06 | B6 |
| G-21 | Sumber waktu tutup pasar Jumat; status offset 60 menit (konstanta terkunci); waktu pembatalan pending Jumat; basis "OP yang rugi" untuk flatten harian | A04.2; TS-07 | B1/B5/B6 |
| G-22 | Kebijakan presisi dan identitas hash (lihat BC-01), derivasi `logic_hash`, komposisi `run_fingerprint`, serialisasi `run_key` | ADR-CODING §2; BC-01/BC-03 | B0/B7 |
| G-23 | Konvensi counterfactual (horizon, sisi harga, exit hipotetis, penyebut R, pelaku komputasi, aturan agregasi sinyal tak dapat dieksekusi) | protokol §3; CV-01 | B4/B7 |
| G-24 | Keberadaan dan definisi "research risk mode" | CV-06 | B5/B7 |
| G-25 | Ambang evaluasi: stabilitas tetangga, metode inferensi/koreksi multi-uji, besaran stres biaya, batas konsentrasi rezim | protokol baris 99 | B8 |
| G-26 | Embargo dan kebijakan reset state; periode run pengembangan/akseptansi (di luar holdout) | manifest §7; CV-03 | B7/B8 |
| G-27 | Perlakuan pass optimizer MT5 pada akuntansi percobaan | CV-07 | B8 |
| G-28 | Nilai dan semantik `log_floor` ("di atasnya": > atau ≥) | `open-items.md` butir 10 | B4/B7 |

### 6.3 Pemetaan batch → keputusan yang memblokir

| Batch | Keputusan yang wajib dipilih lebih dulu |
|---|---|
| B0 | G-22 (presisi dan identitas hash); catatan BC-02 tentang `constants_hash` sementara |
| B1 | G-02, G-06 (jam/zona sesi, DST), G-21 |
| B2 | G-01 (amplitudo berbasis ATR) |
| B3 | G-01, G-03, G-10, G-11, G-16, G-17; persetujuan A02 dengan tabel lengkap |
| B4 | G-01, **G-04** (RR/TP untuk `TradePlan`), G-05, G-14, G-15, G-18, G-23, G-28; persetujuan A01 |
| B5 | G-02, G-06, G-07, G-09 (diperluas), G-13, G-21, G-24 |
| B6 | G-04, G-07, G-15, G-19, G-20, G-21; persetujuan A03 |
| B7 | G-08, G-12, G-22, G-23, G-26; skema beku |
| B8 | G-25, G-26, G-27; semua keputusan sebelumnya di-incorporate |

---

## 7. Audit E — Kontrak coding B0 dan kesiapan build

**Berkas:** `docs/coding/ADR-CODING-B0.md`, `docs/coding/implementation-roadmap.md`, `Types.mqh`, `Constants.mqh`, `tools/param_hash.py`, `scripts/lint_includes.py`, `.github/workflows/ci.yml`, `CsvWriter.mqh`, `GoldScalper.mq5`

**Batas yang ditegaskan:** audit ini bukan kompilasi MetaEditor; kompilasi dan paritas MQL5/Python harus dibuktikan di lingkungan Windows MT5 pemilik.

### 7.1 Status gerbang B0 pada HEAD

| Gerbang (ADR-CODING §8) | Status dokumen | Status audit independen |
|---|---|---|
| Kompilasi MetaEditor | NOT VERIFIED | **NOT VERIFIED** (tidak ada log build) |
| Include lint | NOT VERIFIED | **NOT VERIFIED di CI.** Lokal pada kode `45ac0cb` (tidak berubah): lulus, tetapi cakupan dangkal (BC-06) |
| Paritas hash produksi (5 `.set` nyata) | NOT VERIFIED | **NOT VERIFIED.** Belum ada `.set` ekspor MT5 di repo; vektor MQL5 hard-coded (BC-07) |
| CI hijau pada HEAD PR | NOT VERIFIED | **NOT VERIFIED** (halaman tidak dapat dibuka); workflow tidak berubah sejak run #15 yang gagal |
| Kebersihan repo | NOT VERIFIED | **NOT VERIFIED:** `goldscalper-ea.zip` (119.154 byte; 283 entri termasuk `.git` tertanam; sha256 awalan `9a4e9062b65a3b00`) dan folder ganda masih ada [V] |

### 7.2 Matriks D-01…D-09 (tugas dan uji objektif)

| ID | Tugas di ADR-CODING | Uji objektif yang ditentukan | Verdict | Prasyarat tepat / uji yang kurang |
|---|---|---|---|---|
| D-01 | §2.3 (baris 30–32), §9 | Lima `.set` nyata; perubahan konstanta; field hilang; batas presisi | **PASS\*** | Perlu `.set` ekspor MT5 nyata (UTF-16); skrip MQL5 harus membaca fixture yang sama (BC-07); bergantung G-22 |
| D-02 | §2.2 (baris 22–28) | Vektor hampir-bertabrakan | **FAIL** | Opsi 1 mustahil di MQL5 (BC-01); kebijakan belum dipilih |
| D-03 | §2.1, §2.3 | "Konstanta berubah" diuji | **PARTIAL** | Tidak ada uji kelengkapan: setiap `#define GS_*` harus terklasifikasi (perilaku atau telemetri); gerbang tak dapat dipenuhi selama konstanta OPEN (BC-02) |
| D-04 | §2.1 (baris 12–20) | Tidak ada | **PARTIAL** | `logic_hash` dan `run_fingerprint` tak terdefinisi isinya (BC-03); bertentangan dengan ADR §8.4 tanpa amandemen (AR-06) |
| D-05 | §3 (baris 34–42) | Validasi jumlah kolom/versi (baris 42); lainnya tanpa uji | **PARTIAL** | BC-05 |
| D-06 | §4 (baris 44–51) | Daftar kasus uji lint terinci | **PASS\*** | Perlu manifest dependensi yang dapat dibaca mesin (BC-06) |
| D-07 | §5 (baris 53–55) | Fixture UTF-16 LE, BOM, CRLF, metadata `||` | **PASS\*** | Fixture harus ekspor MT5 nyata; ditulis oleh `make_set.py` juga harus UTF-16 (sudah dinyatakan pada docstring) |
| D-08 | §6–§7 (baris 57–63) | CI hijau pada ref tepat; tidak ada uji versi/`\n`/CHANGELOG | **PARTIAL** | BC-08 |
| D-09 | §9 (baris 79) | Tidak ada | **PARTIAL** | Satu kalimat; tanpa uji; perlu test format per-simbol |

### 7.3 Temuan

#### BC-01 — Opsi presisi hash #1 tidak dapat diimplementasikan di MQL5
- **Klasifikasi:** [I] (alasan teknis di bawah) · **Keparahan:** Tinggi · **Memblokir:** B0 (D-02, D-01 paritas)
- **Lokasi:** `ADR-CODING-B0.md` §2.2 (baris 22–28, opsi 1 baris 25)
- **Bukti:** Opsi 1 mewajibkan "serialize exact user-entered decimal text after strict normalization". Pada MQL5, `input double` menerima nilai bertipe double dari UI atau berkas `.set`; EA tidak menerima teks asli yang diketik pengguna. `DoubleToString` hanya memformat nilai biner terdekat dengan jumlah digit tertentu, yang tidak identik dengan teks asli ("0.1" dan "0.1000000000000000" tidak dapat dibedakan dari double yang sama). Python yang membaca teks `.set` dan MQL5 yang membaca double tidak dapat menghasilkan serialisasi identik untuk semua input.
- **Dampak implementasi:** paritas dua bahasa (gerbang B0) tidak dapat dicapai dengan opsi 1.
- **Koreksi minimal [U]:** pilih opsi 2 dalam bentuk skala per-parameter (bilangan bulat berskala), dengan EA menolak (`INIT_PARAMETERS_INCORRECT`) nilai yang tidak sama dengan nilai berskala dalam toleransi yang ditetapkan, dan Python menolak teks dengan presisi berlebih. Tulis vektor uji berisi nilai hampir bertabrakan (mis. satu langkah di bawah presisi) pada kedua bahasa.
- **Persetujuan pemilik:** Keputusan teknis, direkomendasikan disetujui bersama pemilik karena menolak input tertentu (usulan `G-22`).

#### BC-02 — Gerbang `constants_hash` "lengkap" tak dapat dipenuhi saat konstanta perilaku masih OPEN
- **Klasifikasi:** [V] bagian OPEN; [I] bagian akibat gerbang · **Keparahan:** Tinggi · **Memblokir:** B0 (D-03), O-06
- **Lokasi:** `ADR-CODING-B0.md` §2.1 (baris 15: "complete, explicitly enumerated strategy constants set that affects behavior"), §2.3 (baris 32: "Include every behavior-affecting constant"); register G-05, G-06, G-03, RS-01; `Constants.mqh`
- **Bukti:** Konstanta perilaku yang belum ada atau belum diputuskan: tabel DD (RS-01), jam sesi, ambang spread/margin (G-06), bobot skor (G-05), rumus zona (G-03), TP/BE (G-04). `Constants.mqh` saat ini memuat 13 konstanta yang dicantumkan pada string kanonik (audit sebelumnya).
- **Dampak implementasi:** `constants_hash` yang dihasilkan B0 pasti tidak lengkap; semua data yang dihasilkan sebelum G-xx ditutup tidak dapat dipooling dengan data akhir. Dokumen tidak menyatakan hal ini dan tidak melarang pemakaian data B0 untuk seleksi.
- **Koreksi minimal [U]:** (a) label versi hash berisi status (mis. `PROVISIONAL`) dan larang data dengan label itu masuk seleksi (protokol §7 sudah menyatakan provenance hilang = tidak layak); (b) tambahkan uji klasifikasi: setiap `#define` pada `Constants.mqh` harus ada pada manifest atau pada daftar putih telemetri; (c) ubah gerbang B0 menjadi "mekanisme kelengkapan teruji" bukan "set lengkap".
- **Persetujuan pemilik:** Ya untuk (a)/(c) karena mengubah kriteria gerbang.

#### BC-03 — `logic_hash` dan `run_fingerprint` tidak terdefinisi isinya
- **Klasifikasi:** [V] · **Keparahan:** Sedang · **Memblokir:** B0 (D-04)
- **Lokasi:** `ADR-CODING-B0.md` §2.1 (baris 16–17)
- **Bukti:** `logic_hash` = "identity of the normative logic contract/build inputs"; `run_fingerprint` = komposit dengan "relevant runtime provenance". Kedua frasa tidak menyebut bahan, urutan, maupun mekanisme pemaksaan (mis. uji CI yang gagal bila logika berubah tanpa kenaikan versi). Hubungan dengan kunci kompatibilitas dan `run_key` tidak ada (CV-04).
- **Koreksi minimal [U]:** daftar bahan eksplisit dan mekanisme pemaksaan untuk masing-masing identitas.
- **Persetujuan pemilik:** Tidak (rekayasa), tetapi G-22 merinci.

#### BC-04 — Definisi `param_hash` pada ADR-CODING bertentangan dengan ADR §8.4, `docs/param-hash.md`, dan kode
- **Klasifikasi:** [V] · **Keparahan:** Sedang · **Memblokir:** B0 (D-04), B7
- **Lokasi:** `ADR-CODING-B0.md` baris 14; ADR §8.4 (baris 252); `docs/param-hash.md` baris 5–25; `tools/param_hash.py`; `Utils.mqh` `GS_BuildParamPayload`
- **Bukti:** Kode dan dokumen kontrak hash saat ini memasukkan `constants_hash`, `ea_version`, `fractal_version` ke payload. ADR-CODING melarangnya. Tidak ada A05 (AR-06).
- **Koreksi minimal [U]:** lihat AR-06.
- **Persetujuan pemilik:** Ya.

#### BC-05 — D-05 (penulis CSV): detail konkurensi dan jalur gagal tidak teruji
- **Klasifikasi:** [V] · **Keparahan:** Sedang · **Memblokir:** B0 (D-05)
- **Lokasi:** `ADR-CODING-B0.md` §3 (baris 34–42); `CsvWriter.mqh`, `GoldScalper.mq5` (audit sebelumnya D-05)
- **Bukti:** (a) "concurrency behavior must be explicit" tanpa menyebut mekanisme (flag berbagi berkas atau satu berkas per run); tidak ada uji konkurensi. (b) Baris 39 menyatakan "write a manifest only when valid *and* record the failure path" tanpa menyebut tempat mencatat jalur gagal bila manifest tidak ditulis. (c) `OnDeinit` dipicu pula oleh `REASON_CHARTCHANGE` dan `REASON_PARAMETERS` pada kode saat ini; kontrak tidak membahasnya. (d) Nama kolom `history_from/history_to` yang menyesatkan (berisi waktu mulai/selesai run) tidak tercakup. (e) Hanya jumlah kolom/versi yang punya kriteria uji.
- **Koreksi minimal [U]:** tambahkan kasus uji: dua instance paralel tanpa baris hilang; `INIT_FAILED` menghasilkan catatan di lokasi yang disebut; ganti timeframe tidak menghasilkan manifest ganda; ganti nama kolom lewat versi skema minor/major sesuai ADR §7.2.
- **Persetujuan pemilik:** Tidak untuk uji; ya untuk perubahan nama kolom (skema).

#### BC-06 — D-06 (lint): sumber dependensi tidak dapat dibaca mesin; tabel akan berubah oleh A01
- **Klasifikasi:** [V] bagian tabel; [U] bagian solusi · **Keparahan:** Sedang · **Memblokir:** B0 (D-06), B4
- **Lokasi:** `ADR-CODING-B0.md` §4 (baris 44–51); ADR §3.1 (tabel baris 43–50); AR-03
- **Bukti:** Lint harus "Compare actual include dependencies with ADR-002 §3.1" yang berupa tabel Markdown prosa; A01 akan mengubah tabel itu (TradePlanner, SignalContext, ExitManager). Include pustaka standar harus dibedakan dari proyek (sudah disebut; sebelumnya tercatat `scripts/lint_includes.py` hanya memindai Experts/Include/Indicators dan memperlakukan include berkurung siku sebagai relatif).
- **Koreksi minimal [U]:** manifest dependensi yang dapat dibaca mesin (satu sumber, dirujuk tabel ADR) yang divalidasi lint, dan diperbarui hanya melalui amandemen.
- **Persetujuan pemilik:** Tidak.

#### BC-07 — Paritas: vektor MQL5 hard-coded dan belum ada `.set` ekspor nyata
- **Klasifikasi:** [V] · **Keparahan:** Sedang · **Memblokir:** B0 (D-01)
- **Lokasi:** `ParamHashParity.mq5` baris 11–26 (vektor dan hash ditulis langsung); `tests/fixtures/param_hash/*.set` (berkas teks UTF-8 buatan tangan); ADR-CODING §2.3
- **Bukti:** Kontrak meminta "five actual `.set` fixtures". Fixture saat ini bukan ekspor MT5 (tanpa BOM UTF-16, tanpa metadata optimizer). Skrip MQL5 tidak membaca fixture sehingga dapat menyimpang tanpa terdeteksi; kontrak tidak mewajibkan satu sumber vektor.
- **Koreksi minimal [U]:** satu manifest vektor (mis. JSON) dihasilkan dari fixture `.set` dan dibaca oleh kedua sisi; pemilik menyediakan lima `.set` ekspor MT5.
- **Persetujuan pemilik:** Tidak (tetapi memerlukan berkas dari pemilik).

#### BC-08 — D-08 (versi, dokumentasi, CI): tidak ada uji objektif; jalur `.github` salah rujukan
- **Klasifikasi:** [V] · **Keparahan:** Sedang · **Memblokir:** B0 (D-08)
- **Lokasi:** `ADR-CODING-B0.md` §6–§7 (baris 57–63); rencana baris 106 dan handoff baris 70 (`.github/workflows/ci.yml`); `.github/workflows/ci.yml` pada **akar repo** sedangkan seluruh jalur dokumen relatif terhadap `goldscalper-ea/` (design spec baris 30)
- **Bukti:** Tidak ada uji yang ditentukan untuk: konsistensi `VERSION`/`GS_EA_VERSION`/`#property version`/`DEFAULT_EA_VERSION`/vektor paritas; ketiadaan `\n` literal (masih ada pada `README.md` baris 49 dan `docs/param-hash.md` baris 5 dan 25 [V]); entri CHANGELOG. Pemilihan strategi checkout disebut sebagai tindakan investigasi ("Validate the checkout approach…"), bukan keputusan dengan kriteria. `.github/workflows/ci.yml` tidak dapat ditemukan oleh pemeriksa jalur dari basis `goldscalper-ea/` [V: pemeriksaan rujukan].
- **Koreksi minimal [U]:** daftar uji: satu skrip yang gagal bila sumber versi berbeda; pemindaian `\n` literal pada `docs/`; CI harus hijau pada ref tepat PR; perbaiki konvensi jalur untuk berkas di luar `goldscalper-ea/`.
- **Persetujuan pemilik:** Tidak.

#### BC-09 — Format bukti gerbang tidak ditentukan
- **Klasifikasi:** [U] · **Keparahan:** Sedang · **Memblokir:** penutupan B0
- **Lokasi:** `ADR-CODING-B0.md` §8 (baris 67–75)
- **Bukti:** Gerbang menyebut "build log", "five real .set golden cases" tetapi tidak menentukan lokasi, format, hash, atau penandatangan bukti; tidak ada direktori bukti.
- **Koreksi minimal [U]:** `docs/audit/evidence/` dengan log build MetaEditor (versi build, jumlah error/warning), keluaran paritas (lima pasang hash), dan hash berkas bukti; PR tidak di-merge sebelum seluruhnya ada.
- **Persetujuan pemilik:** Tidak.

---

## 8. Audit F — Tata kelola dan kebersihan repositori

### 8.1 Inventaris dokumen (diff `45ac0cb..21cd7bd`)

| Berkas | Baris | sha256 (12) | Status yang dinyatakan |
|---|---:|---|---|
| `docs/adr-002-alur-logika.md` | 331 | `6a4dccf5302a` | Proposed (+ §12 riwayat, §13 register) |
| `docs/amendments/ADR-002-A01-decision-ownership.md` | 75 | `fe23709ab47d` | Proposed amendment |
| `docs/amendments/ADR-002-A02-zone-state-machine.md` | 63 | `d1746e4bdf96` | Proposed amendment |
| `docs/amendments/ADR-002-A03-basket-execution.md` | 64 | `e8b16fee7c2b` | Proposed amendment |
| `docs/amendments/ADR-002-A04-risk-guard.md` | 41 | `1aa7b1d11463` | Proposed amendment |
| `docs/decisions/strategy-decision-register.md` | 35 | `3f65401f588a` | Non-normatif; semua OPEN |
| `docs/open-items.md` | 26 | `c07b700f8cf6` | Non-normatif (indeks) |
| `docs/evaluation/csv-evaluation-protocol.md` | 99 | `ad71127568d7` | Proposed subordinate |
| `docs/evaluation/dataset-manifest-spec.md` | 89 | `84389b6598b0` | Proposed subordinate |
| `docs/evaluation/trial-ledger-spec.md` | 56 | `e311d3e1ee91` | Proposed subordinate |
| `docs/coding/ADR-CODING-B0.md` | 79 | `590d8858096e` | Proposed coding spec |
| `docs/coding/implementation-roadmap.md` | 60 | `6175a73cc755` | Proposed ordering |
| `docs/audit/independent-audit-handoff.md` | 133 | `6df6147834bb` | Ready for audit |
| `docs/superpowers/specs/2026-12-19-goldscalper-adr-design.md` | 130 | `e65255da1783` | **"Approved design"** (baris 3) |
| `docs/superpowers/plans/2026-12-19-goldscalper-adr-coding-plan.md` | 181 | `c585c590d2ea` | Plan + catatan eksekusi |

### 8.2 Hasil pemeriksaan rujukan dan jalur [V]

Pemeriksa mengekstraksi tautan Markdown `[..](..)` dan jalur berformat `` `docs/…` `` dari 35 berkas dokumen.

| Hasil | Rincian |
|---|---|
| Tautan Markdown rusak | **0** |
| Jalur dalam backtick yang tak dapat dibuka | **3** (semua jenis konvensi/glob, bukan berkas hilang): `.github/workflows/ci.yml` pada handoff (baris 70) dan rencana (baris 106) karena berkas berada di akar repo di luar basis `goldscalper-ea/`; `docs/amendments/ADR-002-A01-*.md` pada handoff baris 14 (pola glob). Lihat BC-08, GV-05 |
| Teks `\n` literal pada dokumen | `README.md` (baris 49), `docs/param-hash.md` (baris 5, 25): belum diperbaiki |
| Rujukan sumber keliru | Register G-07: "D-02/D-03" (RS-05) |
| Baris tabel pada A01 | 0 (AR-03) |
| Label [V]/[I]/[U] pada dokumen baru | 0 pada 9 dokumen; 1 `[U]` pada protokol (GV-02) |

### 8.3 Temuan

#### GV-01 — L-14 tanpa dokumen disposisi; CONTRIBUTING tidak diselaraskan
- **Klasifikasi:** [V] · **Keparahan:** Sedang · **Memblokir:** —
- **Lokasi:** design spec §4 (baris 64: baris "Governance" mencakup L-14); `CONTRIBUTING.md` baris 4–6 (cabang `main`/`develop`/`feature/<modul>`) dan baris 8–10 (format commit `<tipe>(<modul>)`); ADR §9 baris 270 ("Satu cabang dan satu issue per batch")
- **Bukti:** Tidak ada dokumen disposisi untuk L-14; `CONTRIBUTING.md` tidak berubah pada diff. Status ADR kini tercatat di §12–§13, tetapi alur cabang/issue yang bertentangan belum diselesaikan. PR tetap Draft [V: handoff baris 5].
- **Koreksi minimal [U]:** satu catatan disposisi L-14 (di §13 atau dokumen governance) dan perbarui `CONTRIBUTING.md` agar sesuai aturan ADR.
- **Persetujuan pemilik:** Tidak.

#### GV-02 — Label [V]/[I]/[U] tidak dipertahankan
- **Klasifikasi:** [V] · **Keparahan:** Sedang · **Memblokir:** —
- **Lokasi:** design spec §2 butir 6 (baris 26); rencana "Global Constraints" (baris 18)
- **Bukti:** Kedua dokumen mewajibkan label menempel pada temuan sampai terselesaikan. Dokumen amandemen, register, evaluasi, dan coding tidak memuat label (jumlah: 0; protokol 1 `[U]`).
- **Dampak:** pembaca tidak dapat membedakan klaim terverifikasi dari inferensi atau usulan; "Evidence boundary" prosa tidak setara.
- **Koreksi minimal [U]:** tambahkan label pada setiap klaim bukti dan setiap usulan dalam A01–A04 dan dokumen evaluasi/coding.
- **Persetujuan pemilik:** Tidak.

#### GV-03 — Status "Approved design" tanpa bukti persetujuan; kosakata status tidak seragam
- **Klasifikasi:** [V] · **Keparahan:** Sedang · **Memblokir:** —
- **Lokasi:** design spec baris 3; register baris 6–11; ADR §13 (baris "Status Proposed"); amandemen baris 3
- **Bukti:** Design spec berstatus "Approved design" dan menyatakan "Approved document structure" (§3) tanpa nama penyetuju, tanggal, atau bukti. Handoff menyatakan tak ada persetujuan strategi. Kosakata: ADR/amandemen = Proposed/INCORPORATED; register = OPEN/PROPOSED/APPROVED/INCORPORATED; design = Approved. Tidak ada tabel pemetaan.
- **Dampak:** "Approved" dapat salah dibaca sebagai persetujuan atas isi, bukan sekadar struktur dokumen.
- **Koreksi minimal [U]:** catat penyetuju dan ruang lingkup ("struktur dokumen saja"), atau ubah menjadi Proposed; satu kosakata status untuk seluruh set.
- **Persetujuan pemilik:** Ya (pernyataan persetujuan).

#### GV-04 — Rencana mensyaratkan keluaran yang tidak dipenuhi; keputusan penerimaan A02 harus ditolak
- **Klasifikasi:** [V] · **Keparahan:** Sedang · **Memblokir:** penerimaan A01/A02
- **Lokasi:** rencana Task 1 "Produces" (baris 49) dan "Acceptance" (baris 59); "Review Focus" (baris 29); A01 (0 tabel), A02.3 (tabel skeleton)
- **Bukti:** Rencana menetapkan "require a complete transition table before accepting zone state-machine changes". A02 menyatakan sendiri tabelnya "skeleton" (baris 39) dan geometri OPEN. Menurut rencana, A02 tidak boleh diterima. Rencana juga menetapkan tabel pemilik/dependensi sebagai keluaran A01 (AR-03).
- **Koreksi minimal [U]:** perlakukan A01 dan A02 sebagai *draf*; jangan diajukan untuk persetujuan sebelum keluaran terpenuhi.
- **Persetujuan pemilik:** Tidak.

#### GV-05 — Pelacakan rencana dan konvensi jalur
- **Klasifikasi:** [V] · **Keparahan:** Rendah · **Memblokir:** —
- **Lokasi:** rencana Task 1–5 (semua kotak `[ ]`), "Execution record" (baris 156–181); rencana baris 87 (kutip backtick tak seimbang: `` `docs/parameters.md). ``)
- **Bukti:** Kotak centang seluruhnya kosong sementara catatan eksekusi menyatakan drafting selesai (Task 1 Step 6–7, Task 5 Step 1–5 tidak punya bukti eksekusi sendiri: tidak ada hasil "consistency review" tercatat). Baris 87 rusak.
- **Koreksi minimal [U]:** perbarui kotak sesuai realitas, lampirkan bukti untuk langkah verifikasi atau tandai belum dikerjakan; perbaiki baris 87.
- **Persetujuan pemilik:** Tidak.

#### GV-06 — Dokumen lama masih memuat aturan yang akan diubah, tanpa tanda "menunggu amandemen"
- **Klasifikasi:** [V] · **Keparahan:** Sedang · **Memblokir:** pemakaian sebagai basis implementasi
- **Lokasi:** `docs/csv-schema.md` baris 25 dan 36 (`reject_reason` tunggal; GUARD_*/dll. dalam `signals`); `docs/parameters.md` baris 31 (rujukan tabel DD melingkar); `docs/state-machine.md` baris 12 (T5 "tick setelah T4") dan baris 42 (guard tunggal FRIDAY_CLOSE dalam urutan prioritas); `docs/architecture.md`; `docs/roadmap.md` (28 baris) dan `docs/coding/implementation-roadmap.md` (60 baris) dan ADR-002 §9 (tiga peta batch)
- **Bukti:** Dokumen ini tidak diubah sejak `45ac0cb` [V: tidak ada dalam diff]. Isinya konsisten dengan ADR-002 *saat ini*, tetapi akan menjadi basi saat A01–A04 disetujui. Tidak ada penanda "akan digantikan oleh A0x".
- **Dampak:** implementor yang membaca dokumen lama mengikuti aturan yang sudah diproposalkan diubah.
- **Koreksi minimal [U]:** tambahkan banner "menunggu amandemen A0x; ADR-002 yang berlaku" dan satu peta batch kanonik (rujukan dari yang lain).
- **Persetujuan pemilik:** Tidak.

#### GV-07 — Kebersihan repositori: ZIP dan folder ganda tanpa inventaris hasil inspeksi
- **Klasifikasi:** [V] · **Keparahan:** Sedang · **Memblokir:** penutupan B0
- **Lokasi:** akar repo: `goldscalper-ea.zip`; `goldscalper-ea/goldscalper-ea/…`; `ADR-CODING-B0.md` §6 (baris 59: "Record cleanup decisions and hashes")
- **Bukti:** ZIP: 119.154 byte, 283 entri (berisi `.git` tertanam dan versi `0.1.0-skeleton`), sha256 berawalan `9a4e9062b65a3b00`; isinya berbeda dari pohon kerja (README, VERSION, CI, docs, `.gitignore`) [V: `diff -rq` pada audit sebelumnya]. Tidak ada catatan inspeksi/hash/disposisi di dokumen manapun. Bagian handoff "ZIP and duplicate directory cleanup is inspection-led" dipenuhi dalam semangat (tidak ada penghapusan) tetapi tanpa inventaris.
- **Koreksi minimal [U]:** catat hasil inspeksi: perbedaan isi, apakah ada data unik yang belum terwakili di pohon kerja, dan disposisi (arsip di luar repo vs. dihapus) beserta hash sebelum penghapusan apa pun.
- **Persetujuan pemilik:** Ya untuk penghapusan.

#### GV-08 — Pernyataan "Closes #2" pada PR
- **Klasifikasi:** [V] pada saat dibaca · **Keparahan:** Sedang · **Memblokir:** merge
- **Lokasi:** deskripsi PR #3 (dibaca pada audit sebelumnya: "Closes #2" bersama pernyataan B0 belum selesai); handoff §4 (baris 125: "does not authorize merging PR #3")
- **Bukti:** Merge dengan kata kunci penutup menutup issue #2 otomatis walau gerbang B0 NOT VERIFIED. Tidak diperiksa ulang pada HEAD ini; verifikasi sebelum merge.
- **Koreksi minimal [U]:** ganti menjadi rujukan non-penutup sampai gerbang B0 dibuktikan.
- **Persetujuan pemilik:** Tidak.

---

## 9. Evaluasi terhadap kriteria keluar fase audit (handoff §5)

| # | Kriteria | Status |
|---|---|---|
| 1 | Verdict terpisah untuk audit A–F | **Terpenuhi** (§1.1) |
| 2 | Semua temuan pemblokir punya disposisi dan pemilik | **Belum:** disposisi diusulkan pada laporan ini; penugasan pemilik per temuan belum dilakukan |
| 3 | Keputusan pemilik strategi dicatat eksplisit; tanpa default tersirat | **Belum:** G-01…G-12 OPEN; usulan G-13…G-28 menunggu penambahan register |
| 4 | ADR-002 diperbarui sebelum aturan normatif yang disetujui diimplementasikan | **Belum berlaku:** belum ada aturan yang disetujui |
| 5 | Rencana implementasi kode terpisah disiapkan dan disetujui sebelum perubahan MQL5 | **Belum:** tidak boleh dimulai sebelum 2–4 |

---

## 10. Urutan tindak lanjut yang disarankan [U]

| Urutan | Tindakan | Menutup |
|---|---|---|
| 1 | Pemilik membaca §6 dan menambahkan entri register G-13…G-28 (tanpa nilai); perbaiki struktur register | RS-02, RS-05 |
| 2 | Revisi A01: tabel pemilik/dependensi; pemilik `RR_BELOW_MIN`; hubungan TradePlanner–ExitManager; kunci `entry_attempts`; tabel token | AR-01…AR-05, GV-04 |
| 3 | Revisi A02: tabel transisi lengkap per orientasi; batas jendela | TS-01, TS-02, TS-08 |
| 4 | Revisi A03: peristiwa terminal dan pending; fill sebagian; kebijakan lewati/retry | TS-03, TS-04, TS-06 |
| 5 | Tambah A05 (ADR §8.4 hash) dan A06 (ADR §7 skema CSV, versi major `signals`) berstatus Proposed | AR-06, BC-04, CV-04, CV-08 |
| 6 | Revisi ADR-CODING: opsi presisi, status provisional `constants_hash`, definisi `logic_hash`/`run_fingerprint`, daftar uji D-01…D-09, format bukti gerbang | BC-01…BC-09 |
| 7 | Revisi protokol/manifest: dua fase pembekuan, tabel `runs`, satu kunci kompatibilitas, periode run pengembangan, akuntansi pass optimizer, keputusan "research risk mode" | CV-01…CV-09 |
| 8 | Tata kelola: label bukti, L-14, banner dokumen lama, status "Approved", inventaris ZIP | GV-01…GV-08 |
| 9 | Pemilik menyediakan bukti B0 di Windows MT5 (log MetaEditor, lima `.set` ekspor MT5, keluaran paritas) | Gerbang B0 |
| 10 | Audit ulang terhadap revisi sebelum permintaan persetujuan | — |

---

## 11. Pertanyaan audit eksplisit kepada pemilik strategi

1. Apakah pemeriksaan `RR ≥ MinRR` adalah keputusan tingkat sinyal (tercatat di `signals`, memengaruhi G2) atau tingkat entri? (AR-01)
2. Apakah rumus TP/BE yang dikelola ExitManager harus identik dengan rencana awal TradePlanner? (AR-02)
3. Konvensi hitungan jendela 12 bar M5 yang mana? Dan apa perilaku pending ketika SL basket terkena? (TS-01, TS-03)
4. Bagaimana orientasi zona (support/resistance) memetakan "arah tembusan" dan "sisi invalidasi"? (TS-02)
5. Apakah "research risk mode" ada? Bila tidak, bagaimana R yang tak terdistorsi pengali DD dihasilkan? (CV-06)
6. Apakah evaluasi seleksi tahap T2 boleh dimulai tanpa counterfactual yang disetujui? (CV-01)
7. Apakah optimizer MT5 boleh dipakai untuk seleksi, dan bila ya, bagaimana pass-nya dihitung? (CV-07)
8. Apakah B0 boleh menghasilkan `constants_hash` berstatus sementara dengan larangan pemakaian untuk seleksi? (BC-02)
9. Apakah opsi 2 (nilai berskala dengan penolakan presisi berlebih) dapat diterima sebagai kebijakan hash? (BC-01)

---

## Lampiran A — Metode dan reproduksi

```bash
git clone -b build/b0-foundation https://github.com/yudhaforex88-cmyk/goldscalper-ea.git
cd goldscalper-ea && git pull --ff-only && git rev-parse HEAD        # 21cd7bd0…
git diff --stat 45ac0cb HEAD                                         # 15 berkas, semuanya dokumen
git diff --stat 45ac0cb HEAD -- goldscalper-ea/src goldscalper-ea/tools goldscalper-ea/scripts .github   # kosong
grep -rn 'RR_BELOW_MIN\|MinRR' goldscalper-ea/docs/amendments goldscalper-ea/docs/evaluation \
        goldscalper-ea/docs/coding goldscalper-ea/docs/decisions     # tidak ada baris
grep -rniE 'fixed-risk|risk mode|risk_mode' goldscalper-ea/docs/adr-002-alur-logika.md \
        goldscalper-ea/docs/amendments goldscalper-ea/src            # tidak ada baris
```

Penghitungan label dan tabel: pencarian `[V]`, `[I]`, `[U]` pada `docs/amendments`, `docs/evaluation`, `docs/coding`, `docs/decisions`; hitung baris diawali `|` pada A01 dan A03.

## Lampiran B — Yang tidak diaudit

Eksekusi MQL5; kompilasi; kinerja strategi; kebenaran numerik parameter; data pasar; isi issue #2; log CI; keamanan akun dan broker.