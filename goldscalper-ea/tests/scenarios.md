# Skenario Uji

| # | Skenario | Hasil yang diharapkan |
|---|---|---|
| 1 | Zona UTUH lalu close H1 di luar zona | Mode ke Trend hanya setelah close H1; basket lama tidak ikut berubah |
| 2 | Basket terbuka, zona jadi INVALID | Pending dibatalkan; OP terbuka jalan sampai SL/TP/BE |
| 3 | Close M5 di luar zona saat OP2 pending | OP2 dan OP3 dibatalkan; OP1 dibiarkan ke SL |
| 4 | Sentuhan level OP2 dan news mulai di tick yang sama | OP2 dibatalkan |
| 5 | Rugi harian 5% dengan 2 OP profit, 1 OP loss | OP loss ditutup; OP profit jalan; DAILY_LOCK sampai besok |
| 6 | Akun cent vs ECN | Risiko sama; volume step dan komisi berbeda |
| 7 | Jumat dekat penutupan pasar | Semua posisi tertutup 60 menit sebelum pasar tutup |
| 8 | Pergantian DST London dan New York | Jendela sesi bergeser sesuai tanggal |
| 9 | Dua zona bersinyal bersamaan | Zona terdekat dipilih; alasan penolakan lainnya tercatat |
| 10 | Free margin tidak cukup saat fill OP3 | Fill dilewati; fill_reason dicatat |
