> **Status: RINGKASAN TURUNAN — BUKAN SUMBER NORMATIF TERPISAH.** ADR-002 adalah satu-satunya sumber normatif. G-22 identity hierarchy, skala per parameter, payload V2, dan aturan binary64 maksimum 1 ULP telah disetujui serta diinkorporasikan ke ADR-002 §8.4 melalui A05/A07. A01–A04 dan A06 tetap DRAFT/PROPOSED untuk lingkup yang belum disetujui/diinkorporasikan. Inventaris parameter terkunci tetap baseline terpisah; ringkasan ini tidak boleh mengubah nilai, range, atau step. Jika berbeda, ikuti ADR-002 dan parameter-inventory.

# Parameter dan Optimasi — ADR-002 §8

Inventaris lengkap input, tipe MQL5, konstanta, provenance, dan baseline range/step berada di [parameter-inventory.md](parameter-inventory.md), yang dipertahankan sebagai snapshot terkunci. Status pasca-persetujuan G-22/A07 yang lebih baru dijelaskan di [Parameter Inventory Status Addendum 2026-12-22](amendments/parameter-inventory-status-2026-12-22.md). Dokumen ini hanya ringkasan rentang optimasi.

Parameter dibagi berdasarkan tingkat optimasi. EA hanya membaca konfigurasi; EA tidak melakukan optimasi mandiri dan tidak mengubah parameter live.

## Tingkat parameter

| Tingkat | Parameter | Mengubah |
|---|---|---|
| T1a Fraktal | L/R fraktal H1 dan M5 | definisi pivot |
| T1b Zona | amplitudo minimal H1/M5, buffer tembus | definisi zona/tembusan |
| T2 Keputusan | ambang skor M30, RR minimum | seleksi sinyal |
| T3 Eksekusi | buffer SL, faktor penyempitan SL saat news | bentuk trade |
| Terkunci | rasio risiko, batas 3%/5%, tabel DD, bobot skor, sesi, jendela 12 bar, lock 12 bar, jarak OP, re-entry | tidak dioptimasi |

Rentang awal yang tercatat di bawah adalah ruang eksperimen yang diizinkan, bukan rekomendasi nilai final.

| Parameter | Rentang | Langkah |
|---|---:|---:|
| L/R fraktal H1 | 4-7 / 2-3 | 1 |
| L/R fraktal M5 | 2-3 / 1-2 | 1 |
| Amplitudo swing H1 (xATR) | 0,7-1,5 | 0,1 |
| Amplitudo swing M5 (xATR) | 0,2-0,5 | 0,1 |
| Buffer tembus (xATR) | 0,10-0,20 | 0,05 |
| Ambang skor M30 | 35-55 | 5 |
| Buffer SL (xATR) | 0,15-0,50 | 0,05 |
| RR minimum OP1 | 0,8-1,5 | 0,1 |
| Faktor penyempitan SL saat news | 0,4-0,8 | 0,1 |

## Parameter risiko dan DD yang masih menunggu keputusan

Rasio risiko OP 0,5/1/1,5%; batas basket 3%; batas harian 5%; jarak OP 0,15 x ATR M5 dan 0,15 x D dari SL; jeda re-entry 6 bar M5; batas re-entry tetap mengikuti ADR-002. DD tier, batas DD, histeresis, dan perlakuan cashflow tetap OPEN (G-09/G-13).

## Parameter risiko terkunci (sesuai ADR-002, tunduk pada keputusan OPEN)

Rasio risiko OP 0,5/1/1,5%; batas risiko basket 3%; batas harian 5%; tier DD 100/75/50/25%; jam sesi; bobot skor; jendela konfirmasi 12 bar M5; lock 12 bar H1; jarak minimal antar OP 0,15 x ATR M5 dan 0,15 x D dari SL; jeda re-entry 6 bar M5; maksimal 2 basket per zona per hari dan 4 basket per hari. Batas DD tier dan histeresis belum ditetapkan; G-13 OPEN. Nilai 100/75/50/25% yang tercatat adalah label pengali, bukan ambang DD. Jangan inferensikan tabel dari dokumen ini.

## Protokol optimasi

1. Jalankan berurutan T1a -> T1b -> T2 -> T3. Maksimal empat baris parameter bebas dalam satu tahap.
2. Bekukan tingkat sebelumnya di area stabil, bukan hanya titik puncak.
3. Nilai T1 dari G1 (zona), T2 dari G2 (sinyal), T3 dari G3 (R, MAE/MFE).
4. Uji gabungan: max DD <= 15%, PF >= 1,3, minimal 200 trade per periode, set tetangga lolos, lalu uji spread/slippage lebih buruk.
5. Holdout tiga bulan terakhir tidak disentuh sampai kandidat final. Python menetapkan label IS/OOS/holdout berdasarkan tanggal.
6. Catat n_trials. Data dengan logic_hash/constants_hash berbeda tidak digabung.
7. Kandidat .set dari pipeline tetap harus divalidasi ulang di Strategy Tester dan forward test; bukan otomatis siap live.

Dataset awal CSV dibangun dari backtest historis 3-5 tahun melalui MT5 Strategy Tester. Evaluasi dan seleksi dilakukan di pipeline Python terpisah.