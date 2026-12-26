# Skenario Uji

| # | Skenario | Hasil yang diharapkan |
|---|---|---|
| 1 | Zona UTUH lalu close H1 di luar zona | Mode ke Trend hanya setelah close H1; basket lama tidak ikut berubah |
| 2 | Basket terbuka, zona jadi INVALID | Pending dibatalkan; OP terbuka jalan sampai SL/TP/BE |
| 3 | Close M5 di luar zona saat OP2 pending | OP2 dan OP3 dibatalkan; OP1 dibiarkan ke SL |
| 4 | Sentuhan level OP2 dan news mulai di tick yang sama | OP2 dibatalkan |
| 5 | Rugi harian 5% dengan 2 OP profit, 1 OP loss | OP loss ditutup; OP profit jalan; DAILY_LOCK sampai besok |
| 6 | Akun cent vs ECN | Risiko sama; volume step dan komisi berbeda |
| 7 | Weekly/Friday break dekat penutupan pasar | Hanya posisi milik EA pada simbol aktif di-flatten 60 menit sebelum final session close tervalidasi; entry/fill block dimulai lebih awal antara Jumat 19:00 UTC dan trigger flatten |
| 8 | Pergantian DST London dan New York | Jendela sesi bergeser sesuai tanggal |
| 9 | Dua zona bersinyal bersamaan | Zona terdekat dipilih; alasan penolakan lainnya tercatat |
| 10 | Free margin tidak cukup saat fill OP3 | Fill dilewati; fill_reason dicatat |


## A11 — Audit remediation acceptance scenarios

| # | Skenario | Hasil yang diharapkan |
|---|---|---|
| 11 | Jumat close 18:45 UTC | Entry/fill block dan cancel pending pada 17:45 UTC; flatten hanya posisi EA-owned; posisi manual/EA lain tidak disentuh |
| 12 | Jumat close 20:00 UTC | Block dimulai 19:00 UTC |
| 13 | Jumat close 21:58 UTC | Block dimulai 19:00 UTC; flatten pada 20:58 UTC |
| 14 | Jumat CLOSED, Kamis early close tervalidasi | Trigger dihitung 60 menit sebelum penutupan sesi terakhir Kamis; tidak menunggu Jumat 19:00 UTC |
| 15 | Holiday override hilang/stale/konflik | Schedule UNKNOWN; entry dan fills diblokir; protective management tetap berjalan; tidak ada close time rekaan |
| 16 | Simbol tanpa weekly break (24/7) | Weekly-break policy UNKNOWN / Owner policy required; exposure/fills yang bergantung padanya diblokir; tidak ada flatten otomatis |
| 17 | Sabtu/Minggu ketika broker melaporkan sesi simbol aktif | Session London/New York tetap OFF; weekly block tidak dilepas sebelum next validated weekly open |
| 18 | DAILY_LOCK: net P/L < 0, = 0, > 0, UNKNOWN | < 0 dan UNKNOWN ditutup saat DAILY_FLATTEN; = 0 dan > 0 tidak ditutup oleh losing-OP rule |
| 19 | Komisi entry dan fee partial exit dapat ditautkan lewat DEAL_POSITION_ID | Semua biaya teratribusikan dimasukkan satu kali; biaya hipotetis masa depan tidak dimasukkan |
| 20 | Riwayat deal tidak lengkap atau biaya tak dapat dialokasikan | Posisi diklasifikasikan UNKNOWN dan ditutup saat DAILY_FLATTEN |
| 21 | Spread USD/oz, USD/gram, non-USD quote currency | Semua dinormalisasi ke USD/troy oz sebelum dibandingkan dengan 0.30 cap; USD 0.30/gram menjadi sekitar USD 9.331/oz dan gagal |
| 22 | Price-mass unit atau FX conversion tidak diketahui | Spread UNKNOWN; new exposure diblokir |
| 23 | OrderCheck false atau retcode non-zero | Margin check UNKNOWN; new exposure diblokir |
| 24 | OrderCheck true, retcode 0, projected margin_level di bawah/tepat/di atas 300% | <300 gagal; =300 dan >300 lolos; nilai non-finite UNKNOWN |
| 25 | OrderCheck margin == 0 | Tidak ada bypass; keputusan hanya dari margin_level tervalidasi yang wajib >=300% |
| 26 | Spread USD/kg | Konversi menggunakan 1,000 gram per kilogram dan 31.1034768 gram per troy ounce; hasil dibandingkan hanya dalam USD/oz |
| 27 | Spread non-USD quote currency | FX conversion memakai rate dan arah konversi tervalidasi yang sesuai; hasil menjadi USD/oz sebelum cap diterapkan |
| 28 | Point size berubah antar simbol | Native points dihitung dari (Ask-Bid)/SYMBOL_POINT; normalized USD/oz comparison tidak berubah akibat point size |
| 29 | Normalized spread tepat USD 0.30/oz dan sedikit di atas | Equality diterima; nilai di atas cap ditolak |
| 30 | Normalized cap perlu ditampilkan dalam points | Cap dikonversi balik ke native quote-price unit sebelum dibagi SYMBOL_POINT; tidak ada pembagian langsung USD/oz dengan native SYMBOL_POINT |
| 31 | FX/mass conversion hilang, stale, non-finite atau konflik | Spread UNKNOWN; new exposure diblokir; protective management tetap berjalan |


## A12 — F-01 netting ownership acceptance scenarios (2026-12-25)

| # | Skenario | Hasil yang diharapkan |
|---|---|---|
| 32 | Pure GoldScalper netting position | Account margin mode terdeteksi; stable position identifier dan deal history membuktikan exclusive ownership; posisi dapat dilanjutkan pengelolaannya |
| 33 | Manual trade dicampur dengan posisi GoldScalper pada simbol netting yang sama | Ownership menjadi MIXED/UNKNOWN; blok exposure dan pending fills; jangan close/partial close/reverse/modify posisi agregat; critical diagnostic |
| 34 | Transaksi EA lain memengaruhi simbol netting yang dikelola | Perlindungan MIXED/UNKNOWN yang sama seperti transaksi manual |
| 35 | Existing position saat initialization dengan continuity yang tidak dapat diverifikasi | Jangan resume management seolah-olah posisi eksklusif; fail closed untuk exposure/fills dan minta intervensi Owner/operator |
| 36 | Deal history tidak lengkap untuk membuktikan ownership | Ownership UNKNOWN; tidak ada asumsi volume GoldScalper dari Magic Number saja |
| 37 | MIXED/UNKNOWN terdeteksi saat broker-side protective order sudah ada | Broker-side protective order dipertahankan tanpa perubahan; aggregate position tidak dimodifikasi |
| 38 | Recovery setelah simbol menjadi flat | Operasi baru hanya boleh dilanjutkan setelah exclusive ownership dibangun kembali dan tervalidasi |

## A12 — F-02 whole-OP lifecycle P/L acceptance scenarios (2026-12-25)

| # | Skenario | Hasil yang diharapkan |
|---|---|---|
| 39 | Satu partial exit profit, sisa volume floating loss | Seluruh realized partial-exit P/L ditambah floating P/L sisa volume dihitung |
| 40 | Beberapa partial exit dengan realized P/L campuran | Semua realized exit P/L dijumlahkan satu kali pada OP lifecycle yang benar |
| 41 | Partial exit menghasilkan realized loss | Realized loss tetap masuk ke whole-OP result, tidak diabaikan |
| 42 | Entry dan partial-exit commissions/fees | Semua biaya entry dan partial-exit yang telah dibebankan dan teratribusikan dimasukkan tepat satu kali |
| 43 | Fee diatribusikan menggunakan stable position identifier | Fee hanya masuk ke OP yang secara unik dipetakan ke position identifier tersebut |
| 44 | Swap melintasi beberapa partial exits | Realized swap volume yang sudah keluar dan current swap volume tersisa dihitung pada ledger terpisah tanpa overlap |
| 45 | Validasi no-double-counting | Setiap profit, swap, commission dan fee component dihitung tepat satu kali; tidak ada realized/current swap overlap |
| 46 | Deal history tidak lengkap | Whole-OP accounting UNKNOWN; DAILY_FLATTEN menutup hanya bila F-01 ownership verified |
| 47 | Fee tidak dapat diatribusikan secara unik | Whole-OP accounting UNKNOWN; jangan menghilangkan biaya atau menebak alokasi |
| 48 | Net P/L negative, zero, positive dan UNKNOWN | Untuk ownership verified: negative CLOSE; zero/positive DO NOT CLOSE; UNKNOWN CLOSE. F-01 MIXED/UNKNOWN ownership tetap melarang aggregate modification |
| 49 | Required arithmetic fixture: +100 / -80 / -2 / -15 | Whole-OP net P/L = +3; remaining-volume-only result -97 ditolak |
