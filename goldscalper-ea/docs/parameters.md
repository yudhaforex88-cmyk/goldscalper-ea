# Parameter

## Dioptimasi (rentang / langkah)
| Parameter | Rentang | Langkah |
|---|---|---|
| L fraktal H1 / R H1 | 4-7 / 2-3 | 1 |
| L fraktal M5 / R M5 | 2-3 / 1-2 | 1 |
| Amplitudo minimal swing H1 (xATR) | 0,7-1,5 | 0,1 |
| Amplitudo minimal swing M5 (xATR) | 0,2-0,5 | 0,1 |
| Buffer tembus (xATR) | 0,10-0,20 | 0,05 |
| Ambang skor M30 | 35-55 | 5 |
| Buffer SL (xATR) | 0,15-0,50 | 0,05 |
| RR minimum (OP1) | 0,8-1,5 | 0,1 |
| Faktor penyempitan SL saat news | 0,4-0,8 | 0,1 |

## Terkunci
Rasio risiko OP 0,5/1/1,5%, batas basket 3%, batas harian 5%, tabel pengali DD,
jam sesi, jendela konfirmasi 12 bar M5, lock 12 bar H1, bobot skor M30,
jarak minimal antar OP (0,15xATR M5 dan 0,15xD dari SL), jeda re-entry 6 bar M5,
maks 2 basket per zona per hari dan 4 per hari.

## Pengali DD (dari puncak equity sepanjang waktu)
| DD | Pengali | Total basket |
|---|---|---|
| 0-3% | 100% | 3,0% |
| 3-6% | 75% | 2,25% |
| 6-10% | 50% | 1,5% |
| >10% | 25% atau berhenti | 0,75% |
Histeresis: naik satu tingkat setelah DD turun 1% di bawah batas tingkat itu.

## Seleksi (walk-forward)
Median recovery factor lintas jendela; syarat: max DD <= 15%, profit factor >= 1,3,
minimal 200 trade per periode, dan set tetangga juga lolos. Uji ulang dengan spread dan
slippage lebih buruk.
