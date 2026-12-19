# ADR-001: Arsitektur EA Berbasis Zona H1 dengan State Machine Tunggal

Status: Proposed | Tanggal: 2026-12-18

## Konteks
Risiko desain terbesar adalah konflik logika: Bounce dan Trend aktif bersamaan di satu zona,
mode berubah di tengah basket, atau modul risiko dan entry saling menimpa.

## Keputusan
Arsitektur modular dengan **satu sumber kebenaran**: status zona (UTUH, TERTEMBUS, INVALID)
menentukan mode; mode menentukan profil skor, pola M5, letak SL, dan aturan pembatalan.
Semua order lewat satu pintu (`RiskGate`). EA hanya **mencatat** CSV; optimasi dilakukan
skrip Python offline dan EA tidak mengubah parameternya sendiri.

## Opsi
| Opsi | Penilaian |
|---|---|
| A. Monolitik if-else | Cepat dibuat, risiko konflik tinggi, sulit diuji. Ditolak. |
| B. Modular + state machine | Dipilih. Switch eksplisit, CSV terhubung lewat ID. |
| C. EA adaptif self-optimizing | Sulit diaudit, risiko overfitting/drift. Ditolak. |

## Konsekuensi
Lebih mudah: menelusuri alasan sinyal ditolak, menguji tiap modul, membandingkan set via hash.
Lebih sulit: lebih banyak file dan antarmuka; perlu versi untuk fraktal dan skema CSV.
Ditinjau ulang: bobot skor M30, aturan re-entry, tabel pengali DD setelah 3 bulan data live.

## Aturan konflik (urutan penyelesaian)
1. Guard global menang atas semua keputusan lain.
2. H1 menang atas M5.
3. Mode ditentukan status zona, bukan skor atau pola.
4. Dua zona bersinyal di bar yang sama: zona terdekat; jika sama, skor M30 tertinggi.
5. Satu basket aktif per simbol; tidak ada basket arah berlawanan.
6. Pembatalan pending menang atas fill di tick yang sama.
7. Re-entry: jeda 6 bar M5, maks 2 basket per zona per hari, maks 4 per hari.

Dokumen desain lengkap beserta diagram alur ada di dokumen Claude "EA MT5 Scalping XAUUSD".
