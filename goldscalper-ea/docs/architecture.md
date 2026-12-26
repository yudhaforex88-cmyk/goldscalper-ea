> **Status: RINGKASAN TURUNAN — BUKAN SUMBER NORMATIF TERPISAH.** ADR-002 adalah satu-satunya sumber normatif. G-14 telah disetujui dan diinkorporasikan ke ADR-002 §5.3. G-22 identity hierarchy, skala 11 parameter, dan aturan binary64 maksimum 1 ULP telah disetujui dan diinkorporasikan ke ADR-002 §8.4 melalui A05/A07. ARCH-01/A08 tentang portabilitas lintas-broker juga telah disetujui dan diinkorporasikan ke ADR-002 §3.4: Exness hanya sampel, bukan asumsi universal EA. A01–A04 dan A06 tetap DRAFT/PROPOSED untuk lingkup yang belum diinkorporasikan; A02 hanya sebagian diinkorporasikan untuk G-14. Jika ringkasan ini berbeda atau tertinggal, ikuti ADR-002.

# ADR-001: Arsitektur EA Berbasis Zona H1 dengan State Machine Tunggal

Status: Proposed (dilengkapi dan diklarifikasi oleh ADR-002) | Tanggal: 2026-12-18

## Konteks
Risiko desain adalah kepemilikan keputusan yang ganda: status zona/mode berubah tidak konsisten, keputusan sinyal bercampur dengan eksekusi, atau guard menghalangi pengelolaan posisi.

## Keputusan dasar
Arsitektur modular dengan satu sumber kebenaran untuk setiap keputusan. Status zona menentukan mode; mode menentukan profil skor, pola M5, SL, dan aturan pembatalan. EA mencatat CSV; penilaian dan optimasi dilakukan offline oleh pipeline Python. EA tidak mengoptimasi parameter sendiri.

## Klarifikasi normatif dari ADR-002
ADR-002 melengkapi ADR-001 dan menjadi acuan implementasi rinci. Tidak ada perubahan pada alur dasar strategi Market -> Signal -> Risk -> Trade. Pernyataan lama “semua order lewat satu pintu RiskGate” harus dibaca secara spesifik:

- **Open dan fill:** wajib melalui RiskGate. Jalur buka: BasketManager -> RiskGate.Evaluate -> GateDecision -> OrderExecutor.Open. OrderExecutor memvalidasi approved dan kecocokan request_hash.
- **Close dan modify protektif:** dijalankan melalui ExitManager/BasketManager -> OrderExecutor.Close/Modify tanpa RiskGate. Guard hanya memblokir entry/fill; tidak pernah memblokir penutupan atau perlindungan posisi.

Pemilik keputusan, urutan T0-T6, kontrak dependensi, tipe bersama, taksonomi alasan penolakan, state machine, CSV, parameter, invariant, dan batch pembangunan mengikuti ADR-002.

## Opsi
| Opsi | Penilaian |
|---|---|
| Monolitik if-else | Ditolak: konflik keputusan dan sulit diuji. |
| Modular + state machine | Dipilih: kepemilikan keputusan eksplisit dan dapat diuji. |
| EA self-optimizing | Ditolak: sulit diaudit dan berisiko overfitting/drift. |

## Konsekuensi
- Keputusan strategi tetap berada pada modul pemiliknya.
- RiskGate menjadi gate untuk tindakan yang menambah eksposur, bukan untuk exit.
- Telemetry mencakup sinyal diterima maupun ditolak, bukan hanya trade yang dieksekusi.
- Dataset CSV, evaluasi, dan optimasi .set adalah workstream terpisah dari logika EA.

## Aturan konflik
1. Pemilik keputusan mengikuti tabel ADR-002 §2.
2. H1 diproses sebelum M30 dan M5 pada tick yang sama.
3. Mode basket dikunci selama basket aktif.
4. Dua zona bersinyal: zona terdekat, lalu skor M30 tertinggi.
5. Maksimal satu basket aktif per simbol; tidak ada basket arah berlawanan.
6. Pembatalan pending diproses sebelum fill pada tick yang sama.
7. Guard tidak menghalangi close/modify protektif.

ADR-002 mengatur detail implementasi dan mengungguli ringkasan ini bila ada perbedaan.
## Portabilitas lintas-broker — ARCH-01 / A08

GoldScalper EA ditujukan untuk broker MetaTrader 5 yang didukung melalui profil/adaptor tervalidasi. Identitas, kebijakan waktu historis, pemetaan simbol, spesifikasi instrumen, sesi, dan pengecualian jadwal harus berasal dari runtime atau profil berversi. Profil broker tidak boleh mengubah strategi inti. Unknown/stale/conflicting metadata memblokir exposure baru yang bergantung padanya; proteksi posisi yang telah terbuka tetap berjalan bila aman dan valid. Exness hanya environment sampel. G-02, G-06, dan G-21 tetap merupakan keputusan strategi terpisah dan masih mengikuti status pada register.