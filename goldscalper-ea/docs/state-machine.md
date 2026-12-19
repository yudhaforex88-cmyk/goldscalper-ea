# State Machine

## Zona (diputuskan hanya saat close H1)
| Dari | Kejadian | Ke |
|---|---|---|
| (baru) | Pivot lolos filter amplitudo, masuk 4 zona terdekat | UTUH |
| UTUH | Harga masuk zona, tertahan | UTUH (sentuhan +1, maks 2) |
| UTUH | Close H1 di luar zona + buffer tembus | TERTEMBUS |
| UTUH / TERTEMBUS | Close H1 kembali ke dalam atau sisi lawan | INVALID (lock 12 bar H1) |
| INVALID | Lock berakhir | dihapus |

Satu arah saja. Tidak ada INVALID -> UTUH atau TERTEMBUS -> UTUH.

## Switch mode (satu-satunya tempat mode ditentukan)
| Status | Mode | Skor | Pola M5 | SL | Pembatalan pending |
|---|---|---|---|---|---|
| UTUH | BOUNCE | ScoreBounce (melemah) | pin bar / engulfing balik arah | luar zona + buffer | close M5 di luar zona |
| TERTEMBUS | TREND | ScoreTrend (searah) | engulfing / break minor structure | sisi jauh zona + buffer | close M5 kembali ke sisi jauh |
| INVALID | tidak ada | - | - | - | semua pending zona dibatalkan |

Mode dikunci seumur hidup basket. Mode berubah hanya saat close H1.

## Basket
IDLE -> OP1_AKTIF -> OP2_AKTIF -> OP3_AKTIF -> BE_AKTIF -> CLOSED -> (jeda 6 bar M5) -> IDLE
- OP2/OP3 virtual pending dari pivot M5 searah OP1 di antara OP1 dan SL, di dalam zona.
- BE dari struktur M5 yang terbentuk sebelum zona H1 lawan; jika tidak ada, saat TP3 tercapai.
- Overlay (tidak mengganti state utama): NEWS_TIGHTEN, DAILY_FLATTEN.

## Guard global (prioritas, tertinggi menang)
1 DAILY_LOCK | 2 FRIDAY_CLOSE | 3 NEWS_BLOCK | 4 SESSION_OFF | 5 SPREAD_WIDE | 6 MARGIN_LOW

## Urutan evaluasi
Hari baru -> H1 close -> M30 close -> M5 close -> setiap tick. H1 selalu lebih dulu supaya
sinyal M5 melihat status zona dan mode yang sudah final.
