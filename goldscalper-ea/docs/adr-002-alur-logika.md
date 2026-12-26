# GoldScalper EA: Spesifikasi Alur Logika dan Panduan Pembangunan

ADR-002 | Status: Proposed (dokumen secara keseluruhan; keputusan tertentu telah diinkorporasikan per bagian) | 19 Desember 2026 | Basis: repo goldscalper-ea 0.1.0-skeleton, melengkapi ADR-001

> Dokumen acuan. Temuan masalah ditangani lewat amandemen: ubah dokumen ini lebih dulu, catat di bagian 12 (Riwayat amandemen), baru ubah kode.

> **Batas status:** status Proposed berlaku untuk dokumen ADR-002 secara keseluruhan, bukan pembatalan keputusan yang sudah diinkorporasikan. Hanya keputusan yang dinyatakan Approved and incorporated pada §12–13 dan teks normatifnya hadir pada bagian terkait yang mengikat. G-14/A02, G-22/A07, ARCH-01/A08, G-02/A09, G-06/A10–A11, G-21/A09–A11, serta F-01/F-02/A12 memiliki catatan approval/inkorporasi tersendiri; seluruh ruang lingkup A01–A06/A02/A03/A04 yang masih Proposed tetap belum menjadi aturan. Jangan membaca status satu bagian sebagai persetujuan menyeluruh atas ADR-002.

## 1. Tujuan dan prinsip

Dokumen ini acuan tunggal untuk menulis kode: siapa memutuskan apa, kapan, dengan data apa, dan bagaimana hasilnya dicatat. Setiap aturan ditulis agar bisa diuji. Jika kode dan dokumen berbeda, dokumen diamandemen lebih dulu, baru kode.

Prinsip pencegah konflik logika:

1. Satu pemilik per keputusan. Tabel bagian 2 adalah satu-satunya daftar pemilik.
2. Satu arah data: Market -> Signal -> Risk -> Trade. Logging hanya menerima hasil.
3. Keputusan hanya terjadi pada peristiwa waktu tetap (hari baru, close H1, close M30, close M5, tick). Di luar itu modul hanya membaca status.
4. Snapshot: nilai yang dipakai basket (mode, ekuitas dasar, pengali DD, SL) dibekukan saat basket dibuat.
5. Guard hanya menghentikan hal baru (entry, fill). Guard tidak pernah menghalangi penutupan atau perlindungan posisi.
6. Logging pasif: tidak dibaca balik untuk memutuskan, dan gagal menulis log tidak mengubah perdagangan.
7. Parameter dibagi bertingkat (bagian 8) supaya optimasi tidak menyentuh logika.

## 2. Pemilik keputusan

| Keputusan | Pemilik tunggal | Kapan berubah | Dibaca oleh |
|---|---|---|---|
| Pivot terkonfirmasi | PivotFractal (via PivotReader) | bar close, tanpa repaint | ZoneEngine, StructureM5 |
| Status zona | ZoneEngine | hanya close H1 | ModeSwitch, BasketManager, ExitManager, RiskGate |
| Mode | ModeSwitch | hanya close H1; dikunci per basket | ScoreM30, PatternM5, SignalBuilder, BasketManager |
| Skor M30 | ScoreM30 | close M30 | SignalBuilder |
| Pola M5 | PatternM5 | close M5 | SignalBuilder |
| Sinyal diterima/ditolak + alasan | SignalBuilder | close M5 | RiskGate, Logging |
| Guard global | RiskGate (agregator); sumber EquityGuard, SessionFilter, NewsFilter, SpreadFilter, margin | tiap tick | semua yang membuka sesuatu |
| Lot dan risiko | LotCalculator (dipanggil RiskGate) | saat basket dibuat dan tiap fill | OrderExecutor |
| State basket | BasketManager | tiap tick | ExitManager, Logging |
| TP, BE, SL ketat, flatten | ExitManager | tiap tick | OrderExecutor |
| Kirim, ubah, tutup order | OrderExecutor | atas permintaan | - |

## 3. Kontrak antarmuka

### 3.1 Dependensi yang dikoreksi

Hasil audit: beberapa modul punya tanggung jawab yang membutuhkan modul yang belum dideklarasikan. Daftar berikut menggantikan komentar `Boleh memanggil` di header. Setiap `.mqh` wajib meng-`#include` dependensinya sendiri (include guard sudah ada), dan skrip lint membandingkan daftar ini dengan `#include` asli.

| Modul | Boleh memanggil (baru) |
|---|---|
| SignalBuilder | ModeSwitch, ScoreM30, PatternM5, ZoneEngine (baca) |
| RiskGate | Filters, EquityGuard, LotCalculator, AccountProfile, ZoneEngine (baca status) |
| BasketManager | RiskGate, OrderExecutor, StructureM5, ZoneEngine, ModeSwitch (baca) |
| ExitManager | OrderExecutor, StructureM5, ZoneEngine, NewsFilter, SessionFilter, EquityGuard |
| OrderExecutor | Core saja |
| EventLogger | CsvWriter; hanya dipanggil EA, tidak oleh modul lain |

Dua jalur order, supaya guard tidak memblokir exit:

- Jalur buka: BasketManager -> RiskGate.Evaluate -> GateDecision -> OrderExecutor.Open. Open menolak jika `approved` salah atau `request_hash` tidak cocok dengan hash permintaan (fungsi hash ada di Core/Utils). Dengan begitu OrderExecutor tidak perlu memanggil lapisan Risk.
- Jalur tutup/ubah: ExitManager/BasketManager -> OrderExecutor.Close/Modify, tanpa gate.

Konfigurasi: modul menerima struct `Config` (dari Inputs + Constants) lewat `Init`, tidak membaca global langsung.

### 3.2 Tipe bersama (Types.mqh, dikerjakan pertama)

- Enum: `ZoneStatus` (UTUH, TERTEMBUS, INVALID), `Mode` (NONE, BOUNCE, TREND), `BasketState`, `GuardCode` (1..6 sesuai prioritas), `RejectReason`, `ExitReason`.
- Struct: `Zone`, `Signal` (id, zone_id, mode, arah, profil skor, skor + 4 komponen, pola, keputusan, alasan), `GateDecision` (approved, guard_mask, first_guard, lot, risk_target_pct, risk_realized_pct, margin_used_pct, request_hash), `OrderResult` (ticket, harga fill, slippage, retcode, komisi), `EquityState` (peak, dd_pct, tier pengali, ekuitas awal hari, daily_lock), `AccountProfile`, `Config`.

### 3.3 Taksonomi alasan tolak (teks tetap, masuk ke CSV)

NO_ZONE, ZONE_INVALID, MODE_NONE, SCORE_BELOW, NO_PATTERN, WINDOW_EXPIRED, CONFLICT_FARTHER_ZONE, BASKET_ACTIVE, OPPOSITE_BASKET, REENTRY_COOLDOWN, REENTRY_LIMIT_ZONE, REENTRY_LIMIT_DAY, RR_BELOW_MIN, SIGNAL_EXPIRED, LOT_BELOW_MIN, GUARD_DAILY_LOCK, GUARD_FRIDAY_CLOSE, GUARD_NEWS_BLOCK, GUARD_SESSION_OFF, GUARD_SPREAD_WIDE, GUARD_MARGIN_LOW.

### 3.4 Portabilitas lintas-broker (ARCH-01 / A08 — APPROVED)

GoldScalper EA ditujukan untuk MetaTrader 5 lintas broker. Exness hanya broker/environment sampel untuk pengembangan, smoke test, dan pengumpulan evidence; Exness bukan pembatas target broker maupun model universal EA. Dukungan broker tertentu bergantung pada profil dan kapabilitas runtime yang telah divalidasi.

Ketentuan normatif:

1. Identitas broker/perusahaan/server dibaca dari runtime MT5 sebagai fakta observasi. Teks identitas tidak membuktikan timezone, DST, spesifikasi kontrak, atau aturan trading.
2. Fakta broker-spesifik disimpan sebagai profil/data konfigurasi berversi, bukan cabang logika strategi. Profil mencakup kunci/versi, aturan pencocokan identitas, sumber, tanggal review, masa berlaku, kebijakan waktu historis, pemetaan simbol, spesifikasi yang diperlukan, dan jadwal/pengecualian yang relevan.
3. Konversi waktu server hanya boleh dilakukan memakai kebijakan waktu broker yang eksplisit, tervalidasi, dan berlaku untuk tanggal historis event tersebut, termasuk perubahan DST bila berlaku. Offset tidak boleh ditebak dari nama server atau timezone komputer operator.
4. Kebijakan strategi—basis kalender/hari trading, batas rollover, sesi, Friday entry-block, spread, margin, dan risk—tetap netral terhadap broker dan hanya ditetapkan oleh keputusan Owner terkait. Profil broker tidak boleh mengubah atau mengesampingkan kebijakan strategi yang telah disetujui.
5. Instrumen logis strategi harus dipetakan secara eksplisit ke nama simbol aktual broker. Properti simbol seperti point, digits, tick size/value, contract size, volume min/max/step, mode kalkulasi/trading, serta sesi dibaca atau divalidasi terhadap simbol aktif. Jangan mengasumsikan simbol emas selalu bernama XAUUSD atau memiliki spesifikasi ekonomi yang sama.
6. Jadwal sesi reguler bersifat spesifik broker dan simbol. Hari libur, early close, maintenance, dan pengecualian lain memerlukan data bertanggal dengan sumber, versi, serta masa berlaku.
7. Perhitungan spread, jarak stop, tick value, margin proyeksi, komisi, swap, dan volume harus memakai spesifikasi akun/simbol aktif. Satuan yang bergantung pada broker atau mata uang akun harus dinormalisasi atau didefinisikan per profil sesuai kebijakan yang disetujui.
8. Bila profil tidak dikenal, stale, parsial, konflik, atau metadata yang diperlukan tidak valid, kapabilitas terkait berstatus UNKNOWN/INVALID. EA tidak boleh mengganti data tersebut dengan nilai Exness atau asumsi lain. Blokir exposure baru yang memerlukan fakta tersebut; perlindungan posisi EA yang sudah terbuka tetap berjalan sepanjang operasi platform yang aman dan valid tersedia. Catat field yang hilang/konflik dalam diagnostik.
9. Penambahan broker yang didukung harus dapat dilakukan melalui profil/adaptor dan pengujian tanpa mengubah aturan strategi inti.

**Gerbang penerimaan B1 lintas-broker:** uji minimal dua profil broker berbeda (termasuk kebijakan fixed-offset dan DST-changing bila tersedia), replay transisi waktu historis, pemetaan alias/suffix simbol, variasi point/digits/tick/contract/volume step, perbedaan mata uang/leverage/margin mode, jadwal sesi dan dated exception, jalur unknown/stale/conflicting profile, serta determinisme output untuk input event yang telah dinormalisasi. Keberhasilan smoke test Exness saja tidak cukup.

ARCH-01/A08 adalah keputusan arsitektur yang disetujui Owner pada 2026-12-24 dan diinkorporasikan melalui riwayat amandemen §12. Keputusan ini tidak menutup G-02, G-06, atau G-21 dan tidak mengotorisasi implementasi sumber B1. Lihat docs/amendments/ADR-002-A08-cross-broker-portability.md.

## 4. Alur waktu (urutan evaluasi tetap)

Bar close dideteksi dari perubahan waktu buka bar berjalan pada tick pertama bar baru; bar yang diproses selalu indeks 1 (sudah close). Karena itu semua keputusan bar close punya latensi satu tick dan ini dianggap wajar. H1 selalu lebih dulu agar sinyal M5 melihat zona dan mode yang sudah final.

| Langkah | Peristiwa | Aksi berurutan | Dilarang |
|---|---|---|---|
| T0 | setiap tick | snapshot tick (bid, ask, spread, waktu GMT); hitung bitmask guard | - |
| T1 | hari baru (tanggal kalender UTC berubah pada 00:00:00 UTC) | tulis equity_log kemarin; reset penghitung harian; lepas DAILY_LOCK; set ekuitas awal hari | mengubah basket aktif |
| T2 | close H1 | PivotReader H1 -> ZoneEngine.Update -> ModeSwitch.Evaluate -> batalkan pending zona INVALID -> catat zones | mengubah mode basket aktif |
| T3 | close M30 | ScoreM30 untuk zona aktif (cache per zone_id + bar) | memilih mode |
| T4 | close M5 | StructureM5.Update -> aturan batal pending per mode -> PatternM5 -> SignalBuilder | mengirim order |
| T5 | tick setelah T4 | bila sinyal diterima dan basket IDLE: RiskGate.EvaluateEntry -> BasketManager.Create -> OrderExecutor.Open OP1 | - |
| T6 | setiap tick | (a) batalkan pending, (b) ExitManager, (c) fill pending lewat RiskGate | fill sebelum pembatalan |

```
OnTick():
  tk = Snapshot();  guards = RiskGate.Guards(tk)        // bitmask prioritas 1..6
  if NewDay():        DayRollover()                      // T1
  if NewBar(H1):      H1Close()                          // T2
  if NewBar(M30):     M30Close()                         // T3
  if NewBar(M5):      M5Close(); sig = SignalBuilder.Result()   // T4
  if sig.accepted and sig.bar == CurrentM5Bar and Basket.IsIdle():
       TryOpen(sig, guards)                              // T5, diulang tiap tick sampai close M5 berikutnya
  Basket.CancelPending(tk)                               // T6a
  Exit.Run(tk, guards)                                   // T6b
  Basket.TryFills(tk, guards)                            // T6c
  Logger.Flush(events)                                   // pasif

TryOpen(sig, guards):
  dec = RiskGate.EvaluateEntry(sig, guards)
  if not dec.approved: log(sig, dec.reason); return      // sinyal tetap hidup sampai bar M5 berakhir
  b = Basket.Create(sig, dec)                            // snapshot mode, ekuitas, pengali, SL
  Executor.Open(b.OP1, dec)
```

Sinyal hanya berlaku selama bar M5 setelah closenya. Bila belum lolos gate sampai close M5 berikutnya, statusnya SIGNAL_EXPIRED.

### 4.1 Identitas trading-day (G-02 — APPROVED AND INCORPORATED, 2026-12-24)

1. Basis kalender EA trading-day adalah UTC.
2. Pergantian trading-day terjadi pada **00:00:00 UTC**, inklusif untuk tanggal UTC yang baru. Trading-day key adalah tanggal kalender UTC.
3. Waktu server broker hanya boleh dinormalisasi ke UTC menggunakan profil broker berversi yang eksplisit, tervalidasi, dan berlaku untuk tanggal historis event tersebut, termasuk aturan DST/offset historis. Nama broker/server maupun timezone komputer operator bukan bukti offset.
4. Jika profil waktu tidak tersedia, tidak valid, kedaluwarsa, atau ambigu, hasil konversi dan trading-day key adalah `UNKNOWN`; jangan menggunakan default broker lain. Blok exposure baru yang membutuhkan identitas hari tersebut dan pertahankan protective management posisi EA yang sudah terbuka.
5. Swap rollover broker adalah peristiwa terpisah dan tidak mereset penghitung harian, tidak melepas `DAILY_LOCK`, serta tidak mengubah trading-day key.
6. Ambil `TimeCurrent()` satu kali sebagai timestamp market-event per snapshot tick. Pada Strategy Tester, timestamp historis yang sama dengan versi profil waktu yang sama wajib menghasilkan UTC dan trading-day key yang deterministik. Jangan menggunakan `TimeGMT()` untuk menebak offset historis server di tester.
7. Equity baseline, deposit, withdrawal, credit, dan balance adjustment tetap tunduk pada G-09; keputusan G-02 tidak mengubah aturan cash-flow.

## 5. State machine detail

### 5.1 Zona (diputuskan hanya di T2)

| Dari | Kejadian | Ke |
|---|---|---|
| (baru) | pivot H1 lolos amplitudo, masuk 4 zona terdekat | UTUH |
| UTUH | bar H1 menyentuh zona dan close tidak menembus buffer | UTUH, sentuhan +1 (maks 2; per bar H1) |
| UTUH | close H1 di luar zona + buffer tembus | TERTEMBUS |
| UTUH atau TERTEMBUS | close H1 kembali ke dalam atau ke sisi lawan | INVALID, lock 12 bar H1 |
| INVALID | lock berakhir | dihapus |

Aturan: hanya maju, tidak ada INVALID -> UTUH. Peringkat 4 terdekat dihitung ulang tiap close H1. Zona yang turun dari peringkat 4 dihapus, kecuali ada basket aktif atau pending di zona itu (tetap dipantau sampai basket CLOSED). Zona dengan sentuhan lebih dari 2 tidak menghasilkan sinyal Bounce. Batas zona tidak berubah sejak dibuat (supaya log konsisten).

### 5.2 Mode

UTUH -> BOUNCE. TERTEMBUS -> TREND. INVALID -> NONE. Dievaluasi hanya di T2. Setelah basket dibuat, mode basket dikunci; bila zona menjadi INVALID saat basket aktif, pending dibatalkan sedangkan OP yang sudah terbuka berjalan sampai SL/TP/BE.

### 5.3 Pembentukan sinyal (T4)

1. Kandidat: zona berstatus UTUH atau TERTEMBUS dengan mode bukan NONE; arah mengikuti mode (Bounce balik dari zona, Trend searah tembusan).
2. Skor M30 profil sesuai mode (ScoreBounce atau ScoreTrend) harus lolos ambang. Saat lolos pada event close M30, jendela konfirmasi 12 bar M5 dibuka dengan timestamp event tersebut sebagai batas pembukaan.
3. **Batas hitung jendela (G-14, APPROVED 2026-12-21):** candle M5 yang waktu close-nya sama dengan timestamp pembukaan jendela tidak dihitung. Bar 1 adalah candle M5 pertama yang waktu close-nya lebih besar daripada timestamp pembukaan. Hitung candle M5 yang telah close setelah timestamp tersebut secara berurutan sampai bar 12; bar ke-12 termasuk dalam jendela dan tetap dievaluasi untuk pola. Bila tidak ada pola yang memenuhi syarat setelah evaluasi bar ke-12 selesai, hasilnya WINDOW_EXPIRED. Bila pola memenuhi syarat pada bar ke-12, proses pemeriksaan lanjutan yang sudah ditetapkan sebelum menyatakan expiry.
4. RR OP1 minimal terpenuhi, kalau tidak RR_BELOW_MIN.
5. Konflik dua zona di bar yang sama: zona terdekat; imbang: skor M30 tertinggi; yang lain ditolak dengan CONFLICT_FARTHER_ZONE dan tetap dicatat.
6. Cek basket aktif atau arah lawan, lalu batas re-entry (jeda 6 bar M5, maks 2 basket per zona per hari, maks 4 per hari).
7. Output: satu objek `Signal` berisi keputusan dan alasan. SignalBuilder tidak mengirim order dan tidak menilai guard.

### 5.4 Basket

IDLE -> OP1_AKTIF -> OP2_AKTIF -> OP3_AKTIF -> BE_AKTIF -> CLOSED -> (jeda 6 bar M5) -> IDLE. State bisa melompat ke CLOSED dari state mana pun karena SL atau flatten.

- OP2 dan OP3 adalah pending virtual dari pivot M5 searah OP1, di antara OP1 dan SL, di dalam zona. Jarak minimal 0,15 x ATR M5 antar OP dan 0,15 x D dari SL (D = jarak OP1 ke SL).
- Satu SL bersama. SL: Bounce di luar zona + buffer; Trend di sisi jauh zona + buffer. SL hanya boleh bergerak ke arah proteksi.
- BE dari struktur M5 yang terbentuk sebelum zona H1 lawan; jika tidak ada, saat TP3. TP dipotong di tepi zona H1 lawan; H1 menang atas M5.

Pembatalan pending OP2/OP3:

| Kejadian | Bounce | Trend |
|---|---|---|
| Close M5 di luar zona | batal (OP1 dibiarkan ke SL) | - |
| Close M5 kembali ke sisi jauh zona | - | batal |
| Zona jadi INVALID (T2) | batal | batal |
| News mulai | batal | batal |
| DAILY_LOCK atau FRIDAY_CLOSE | batal | batal |
| Akhir sesi | batal | batal |

### 5.5 Matriks guard (menyelesaikan konflik guard vs exit)

Prioritas menentukan alasan utama yang dicatat. Efek semua guard yang aktif tetap berlaku (bitmask).

| Guard | Sumber | Entry baru | Pending | Fill | Posisi terbuka |
|---|---|---|---|---|---|
| 1 DAILY_LOCK | EquityGuard | blok | batal | blok | DAILY_FLATTEN: evaluasi whole-OP lifecycle P/L sesuai F-02/A12; untuk OP dengan ownership terverifikasi, < 0 atau accounting UNKNOWN ditutup; = 0 atau > 0 tidak ditutup oleh losing-OP rule. F-01 MIXED/UNKNOWN ownership guard melarang close/modify aggregate netting position; kunci sampai hari trading UTC berikutnya |
| 2 FRIDAY_CLOSE | SessionFilter | blok mulai Jumat 19:00 UTC | batal menurut event G-21 | blok | flatten posisi EA pada simbol aktif 60 menit sebelum close aktual broker/simbol |
| 3 NEWS_BLOCK | NewsFilter | blok (30 menit sebelum, 15 sesudah) | batal bila mulai | blok | NEWS_TIGHTEN: SL x faktor, hanya mengetatkan |
| 4 SESSION_OFF | SessionFilter | blok | batal hanya saat union sesi berubah ACTIVE -> OFF | blok | lanjut; proteksi posisi tidak terganggu |
| 5 SPREAD_WIDE | SpreadFilter | blok | tetap | tunda, coba tick berikutnya | lanjut |
| 6 MARGIN_LOW | RiskGate | blok | tetap | lewati, catat fill_reason (sekali per pending) | lanjut |


#### Keputusan Owner G-06 — APPROVED AND INCORPORATED (2026-12-24)

**Session policy**
- London: 08:00 inclusive–17:00 exclusive, `Europe/London`.
- New York: 08:00 inclusive–17:00 exclusive, `America/New_York`.
- Eligibility is the union of both sessions, Monday–Friday in each session's own local calendar. Saturday and Sunday are not eligible session days, even if the broker symbol has a Sunday opening. DST is resolved independently with versioned timezone rules. The combined state stays `ACTIVE` while either session is active; session-end pending cancellation occurs only when the union changes `ACTIVE` -> `OFF`. `SESSION_OFF` does not close or block protective management of existing positions.

**Spread policy**
- Absolute cap for the logical gold instrument: **0.30 USD per troy ounce** for every supported gold symbol after quote-currency and price-mass-unit normalization. Both the absolute and relative spread tests must pass.
- Relative cap: `spread_price / ATR_M5 <= 0.25`, equality accepted, and only when the G-01 ATR M5 definition and runtime ATR value are valid.
- `spread_price = Ask - Bid` is measured in the active symbol's quote-price units. The validated symbol profile must identify quote currency and mass unit per quoted price unit. Normalize both currency and mass unit to USD per troy ounce using a valid, versioned conversion profile; use 31.1034768 grams per troy ounce for USD/gram quotes. Unknown/stale/invalid unit or conversion metadata returns `UNKNOWN` and blocks new exposure. Do not infer mass unit from symbol name or contract size.
- Native points are `spread_points = (Ask - Bid) / SYMBOL_POINT`, using the active symbol's native quote-price units. The absolute acceptance comparison is performed in the normalized domain: `spread_USD_per_troy_ounce <= 0.30`. Never divide a normalized USD/oz value directly by the symbol's native `SYMBOL_POINT`. If a points equivalent of the normalized cap is needed for telemetry, first convert USD/oz back into the active symbol's native quote-price unit using the inverse of the validated quote-currency and mass-unit conversions, then divide that native price amount by `SYMBOL_POINT`. Validate positive `SYMBOL_POINT` and `SYMBOL_TRADE_TICK_SIZE`.
- Absolute comparison is inclusive: accept `spread_price <= 0.30` USD/oz after required normalization. Relative comparison is inclusive: accept `spread_atr_ratio <= 0.25`. If either cap is exceeded, block new entries and pending fills.
- If G-01 ATR or the runtime ATR M5 value is missing/invalid, return `UNKNOWN` and block new exposure requiring the spread gate; do not silently fall back to absolute-only spread evaluation.

**Projected margin policy**
- The controlling metric is `MqlTradeCheckResult.margin_level`, the projected margin level after the candidate trade operation, in percent.
- Minimum projected margin level: **300%**. Equality is accepted: allow an exposure-increasing operation only when the validated projected value is `>= 300.0`.
- Run `OrderCheck()` against the exact candidate request before each exposure-increasing operation, including OP1 and each OP2/OP3 fill attempt; use the resulting cumulative account margin values.
- An exposure increase passes the pre-check only when `OrderCheck()` returns true, `MqlTradeCheckResult.retcode == 0`, and projected fields are internally valid. A false return or any non-zero retcode is invalid/UNKNOWN and blocks new exposure. Require finite `margin_level >= 300.0`. The `margin` field is not a substitute for `margin_level`: `margin == 0` never bypasses the 300% threshold; a finite level below 300 (including 0) fails, and a non-finite/unavailable level is UNKNOWN. `OrderCheck()==true` alone does not guarantee execution; actual trade execution remains subject to server response in B6.
- Protective management of existing EA-owned positions must remain available; G-20 separately governs retry/defer/skip and partial-fill mechanics.

**Optimizer and scope boundary**
- The 0.30 USD/oz spread cap, 0.25 ATR_M5 relative cap, 300% projected margin floor, session intervals and comparison boundaries are locked risk/session policy, not optimizer inputs.
- G-01 remains independently OPEN. The relative spread test cannot be activated in production until G-01 defines the ATR M5 calculation and required validity contract.

#### Keputusan Owner G-21 — APPROVED AND AMENDED (2026-12-24; A11)

1. Friday entry block tetap 19:00 UTC sebagai batas Jumat paling lambat. Trigger blok pra-jeda adalah waktu yang lebih awal antara Jumat 19:00 UTC dan 60 menit sebelum close tervalidasi dari sesi trading terakhir sebelum weekly interruption.
2. Sejak trigger lebih awal tersebut, blok semua exposure baru: OP1 entry dan seluruh pending fills. Batalkan virtual pending OP2/OP3 pada trigger yang sama, sebelum evaluasi fill pada tick yang sama.
3. PRE_BREAK_FLATTEN terjadi 60 menit sebelum penutupan tervalidasi sesi terakhir sebelum weekly interruption. Tutup hanya posisi GoldScalper pada simbol aktif yang dikelola EA (Magic Number/ownership key + symbol); jangan menutup posisi manual atau EA lain.
4. Weekly interruption mencakup weekend closure dan jeda tambahan yang ditetapkan kalender libur/early-close bertanggal. Bila Jumat CLOSED, gunakan sesi trading terakhir sebelumnya yang ditetapkan jadwal valid; misalnya Kamis early close. Jangan menunggu Jumat 19:00 UTC jika trigger pra-penutupan terjadi lebih awal.
5. Jadwal reguler berasal dari metadata sesi broker/simbol aktif; libur dan early close wajib memakai override bertanggal, bersumber, berversi, dan tervalidasi. Jika jadwal/override hilang, stale, parsial, konflik atau ambigu, status menjadi UNKNOWN: blok entry baru dan pending fills, pertahankan protective management, catat diagnostik kritis, dan jangan mengarang close time/emergency flatten.
6. Simbol tanpa weekly interruption (continuous/24-7) tidak memiliki close/flatten time yang boleh diinferensikan. Tandai weekly-break policy UNKNOWN / OWNER POLICY REQUIRED; blok exposure/fills yang bergantung pada kebijakan itu dan pertahankan protective management sampai kebijakan Owner terpisah disetujui.
7. Weekly-break block aktif selama jeda dan baru dilepas pada pembukaan sesi trading mingguan berikutnya yang tervalidasi. Session gate London/New York tetap wajib lulus.
8. Untuk DAILY_LOCK, DAILY_FLATTEN menutup OP dengan net P/L per posisi strictly < 0 atau UNKNOWN. Net P/L = 0 atau > 0 tidak ditutup oleh aturan losing-OP ini.
9. Rekonstruksi net P/L memakai floating position profit + current position swap + seluruh commission/fee yang dapat diatribusikan ke stable position identifier (POSITION_IDENTIFIER / DEAL_POSITION_ID), termasuk biaya entry dan partial exit yang sudah tercatat. Jangan masukkan biaya close hipotetis yang belum dibebankan. Data deal/biaya tidak lengkap atau tidak dapat ditautkan secara unik menghasilkan UNKNOWN dan posisi ditutup saat DAILY_FLATTEN.
10. Deposit, withdrawal, credit, balance adjustment, dan perlakuan equity baseline tetap menjadi ruang lingkup G-09.

#### F-01 — Kepemilikan simbol pada akun netting (APPROVED, 2026-12-25; A12)

1. Validasi `ACCOUNT_MARGIN_MODE` saat inisialisasi dan klasifikasikan model posisi. `ACCOUNT_MARGIN_MODE_RETAIL_HEDGING` mempertahankan perilaku hedging yang ada tanpa perubahan; model netting (`ACCOUNT_MARGIN_MODE_RETAIL_NETTING` dan `ACCOUNT_MARGIN_MODE_EXCHANGE`) tunduk pada exclusive symbol ownership.
2. Akun netting hanya didukung bila setiap simbol yang dikelola eksklusif dikendalikan GoldScalper. Sebelum melanjutkan pengelolaan posisi yang sudah ada, validasi kesinambungan kepemilikan menggunakan stable position identifier dan deal history.
3. Magic Number saja bukan bukti kepemilikan eksklusif atas volume posisi netting agregat. Pantau transaksi trading eksternal yang memengaruhi simbol netting yang dikelola; transaksi manual atau EA lain pada simbol tersebut menjadikan ownership MIXED/UNKNOWN.
4. Saat ownership MIXED/UNKNOWN: blok exposure baru dan pending fills untuk simbol itu; jangan close, partial close, reverse, atau modify posisi agregat; jangan menghitung volume yang diasumsikan milik EA; pertahankan broker-side protective orders tanpa perubahan; keluarkan critical diagnostic yang menyebut simbol dan kegagalan ownership; minta intervensi Owner/operator.
5. Operasi normal hanya boleh dilanjutkan setelah simbol flat dan exclusive ownership GoldScalper dibangun kembali serta tervalidasi. Tidak boleh fallback diam-diam ke asumsi ownership hedging.

#### F-02 — Rekonstruksi whole-OP lifecycle P/L (APPROVED, 2026-12-25; A12)

**Supersession and source-of-truth clarification:** A11 remains unchanged as historical evidence. Any earlier A11-era DAILY_FLATTEN accounting summary or wording that could be read as a complete formula is superseded/refined for F-02 by this A12 whole-OP lifecycle rule. For the current normative accounting basis, use only the formula and component rules in this subsection; do not apply a remaining-volume-only or competing A11-era formula.

`Whole OP Net P/L = Realized Trade P/L + Remaining Floating P/L + Realized Swap + Current Position Swap + Attributable Commissions + Attributable Fees`

Gunakan `POSITION_IDENTIFIER` / `DEAL_POSITION_ID` dan pemetaan OP-to-position yang eksplisit serta unik. Masukkan seluruh realized P/L partial exit, floating P/L volume tersisa, realized swap pada deal volume yang sudah keluar, current position swap pada volume tersisa, serta komisi dan fee entry/exit yang sudah dibebankan. Pertahankan tanda broker. Setiap komponen accounting dihitung tepat satu kali; realized swap dan current position swap harus berasal dari bagian lifecycle yang tidak tumpang tindih. Jangan masukkan biaya penutupan hipotetis.

Deal history tidak lengkap, mapping OP ambigu, atau biaya/swap tidak dapat diatribusikan dengan andal menghasilkan UNKNOWN; jangan mengganti hasil dengan P/L volume tersisa. Untuk OP yang ownership-nya terverifikasi: net P/L < 0 ditutup; = 0 dan > 0 tidak ditutup oleh losing-OP rule; UNKNOWN ditutup. F-01 MIXED/UNKNOWN ownership guard lebih dahulu: aggregate netting position tidak boleh ditutup atau diubah saat ownership MIXED/UNKNOWN, termasuk ketika accounting result UNKNOWN.

Contoh wajib: realized partial-exit P/L +100, remaining floating P/L -80, realized swap -2, attributable commissions/fees -15 = whole-OP net P/L **+3**, bukan -97.

### 5.6 Konflik yang mungkin dan penyelesaiannya

| Konflik | Penyelesaian | Dijaga di | Uji |
|---|---|---|---|
| Touch OP2 dan news mulai di tick sama | batal menang atas fill (T6a sebelum T6c) | BasketManager | skenario 4 |
| H1 close mengubah zona saat basket aktif | mode basket terkunci; pending batal; OP terbuka lanjut | ModeSwitch, BasketManager | skenario 1, 2 |
| Flatten harian vs TP bertahap | flatten menang (guard 1) | ExitManager | skenario 5 |
| NEWS_TIGHTEN vs BE | SL yang lebih protektif menang | ExitManager | tambah skenario |
| Dua zona bersinyal | zona terdekat, lalu skor | SignalBuilder | skenario 9 |
| Sinyal arah lawan saat basket aktif | ditolak OPPOSITE_BASKET | SignalBuilder | tambah skenario |
| TP dipotong zona lawan vs BE struktur M5 | H1 menang atas M5 | ExitManager | tambah skenario |
| Margin kurang saat fill OP3 | fill dilewati, dicatat | RiskGate | skenario 10 |
| Friday close vs news block | keduanya aktif; close tetap jalan karena exit tidak dihalangi guard | ExitManager | skenario 7 |

## 6. Risiko, lot, ekuitas

1. EquityGuard menyimpan puncak ekuitas sepanjang waktu. DD = (puncak - ekuitas) / puncak. Tier pengali dari tabel DD di parameters.md (100/75/50/25%) dengan histeresis: naik satu tingkat setelah DD turun 1% di bawah batas tier itu.

Catatan status: batas DD per tier dan semantik histeresis belum lengkap/terkonfirmasi pada register; lihat G-13. Angka 100/75/50/25% adalah label pengali yang tercatat, bukan batas DD. Sampai G-13 disetujui dan tabel normatif dilengkapi, jangan menginferensikan ambang atau memilih tier yang belum ditetapkan.
2. Saat basket dibuat: bekukan ekuitas dasar dan pengali. Risiko target OP = 0,5 / 1 / 1,5% x pengali x ekuitas dasar. Total basket tidak melebihi 3% x pengali. Perubahan DD di tengah basket hanya berlaku untuk basket berikutnya.
3. Lot per OP = risiko uang / (jarak entry ke SL bersama x nilai per titik). Normalisasi ke volume step. Bila hasil di bawah volume minimum, ditolak LOT_BELOW_MIN, tidak dibulatkan naik (agar risiko tidak melebihi target). Catat `risk_target_pct` dan `risk_realized_pct`.
4. AccountProfile (cent atau ECN) hanya memengaruhi volume min/step, komisi, dan margin; persentase risiko sama.
5. DAILY_LOCK: (ekuitas awal hari - ekuitas sekarang termasuk floating) / ekuitas awal hari mencapai 5%.
6. Margin dicek di RiskGate sebelum tiap fill, bukan hanya di OP1.

## 7. Data CSV: dikelompokkan per tahap keputusan

### 7.1 Kelompok

| Grup | File | Ditulis dari | Batch | Metrik penilaian (bukan hanya profit) |
|---|---|---|---|---|
| G0 Identitas | config_snapshot, run_manifest | OnInit | B0 | param_hash, logic_hash, constants_hash identik untuk run yang sama |
| G1 Struktur pasar | zones | ZoneEngine | B3 | umur zona, bars_to_break, tingkat tahan per sentuhan |
| G2 Corong sinyal | signals (termasuk ditolak) | SignalBuilder | B4 | rasio diterima, presisi per bucket skor, distribusi alasan tolak |
| G3 Eksekusi | baskets, orders | Basket/Exit/OrderExecutor | B6 | R per basket, MAE/MFE, slippage, ops_filled_count |
| G4 Risiko akun | equity_log | EquityGuard | B5 | DD dari puncak, hari DAILY_LOCK, risiko terpakai |

Relasi: zone_id -> signal_id -> basket_id -> ticket, semuanya dengan run_id. Satu grup hanya ditulis modulnya sendiri (lewat EA), satu penulis per file.

### 7.2 Aturan skema

1. Setiap file punya empat blok kolom berurutan: kunci (run_id, id, schema_version), konteks (fakta saat keputusan: harga, ATR, spread, jam), keputusan (hasil modul + alasan), hasil (diisi kemudian). Simpan nilai mentah (komponen skor, jarak dalam ATR), bukan hanya lolos atau gagal.
2. `schema_version` per file, format major.minor. Tambah kolom di akhir = minor (ingest tetap menerima). Ubah arti, hapus, atau ubah urutan = major (ingest menolak sampai diperbarui).

   Keputusan Owner 2026-12-23 untuk implementasi G0: param_hash_version ditambahkan sebagai kolom terakhir pada config_snapshot (32 field) dan run_manifest (17 field). Penambahan append-only memakai schema G0 1.1, bukan major 2.0. File memakai suffix versi (config_snapshot_v1_1.csv dan run_manifest_v1_1.csv); writer memvalidasi header sebelum append dan tidak mencampur row antar-schema.
3. ID deterministik: zone_id = hash(simbol, TF, waktu pivot, tipe); signal_id = zone_id + waktu bar M5; basket_id = signal_id + urutan. Peristiwa pasar yang sama punya ID yang sama di semua set parameter sehingga bisa dibandingkan.
4. `log_floor` skor (konstanta terkunci, usulan 25, di bawah rentang ambang 35-55): sinyal dengan skor di atasnya dicatat walau ditolak, sehingga ambang bisa dievaluasi ulang offline tanpa menjalankan ulang. Batasan: replay offline tidak meniru interaksi antar-basket, jadi kandidat akhir tetap divalidasi ulang di tester.
5. Flush: zones dan signals periodik lewat OnTimer dan saat OnDeinit; baskets dan orders saat basket selesai; equity_log saat hari baru. Folder live dan tester terpisah. Di Strategy Tester, file ditulis ke sandbox agent, jadi pakai FILE_COMMON atau salin dari folder agent; CSV berita memakai `#property tester_file`.
6. Kegagalan tulis menaikkan penghitung `log_errors`, tidak menghentikan EA.

### 7.3 Perubahan skema yang diusulkan sebelum v1.0 dikunci

- signals: ganti `structure_id_op2/op3` (tidak ada tabelnya) dengan `op2_struct_time`, `op2_struct_price`, `op3_struct_time`, `op3_struct_price`.
- baskets: tambah `op2_end_reason` dan `op3_end_reason` (FILLED, CANCEL_M5_OUT, CANCEL_ZONE_INVALID, CANCEL_NEWS, CANCEL_GUARD, EXPIRED), karena pending virtual tidak punya ticket. Definisikan `tolerance_used` atau hapus.
- config_snapshot: tambah `ea_version`, `logic_hash`, `constants_hash`, `fractal_version`.
- Semua file: sertakan `ea_version` dan `param_hash`. equity_log: tambah `log_errors`.

## 8. Parameter dan anti-overfitting

### 8.1 Tingkat parameter

| Tingkat | Parameter (dari parameters.md) | Mengubah apa |
|---|---|---|
| T1a Fraktal | L/R fraktal H1, L/R fraktal M5 | apa yang dianggap pivot |
| T1b Zona | amplitudo minimal H1 dan M5, buffer tembus | apa yang dianggap zona dan tembusan |
| T2 Keputusan | ambang skor M30, RR minimum | sinyal mana yang lolos |
| T3 Eksekusi | buffer SL, faktor penyempitan SL saat news | bentuk trade |
| Terkunci | rasio risiko, batas 3% dan 5%, tabel DD, bobot skor, sesi, jendela 12 bar, lock 12 bar, jarak antar OP, re-entry | tidak pernah dioptimasi |

### 8.2 Optimasi bertahap

- Urutan T1a -> T1b -> T2 -> T3. Tiap tahap hanya melepas parameter tingkatnya (maksimal 4 baris parameter bebas sekaligus); tingkat sebelumnya dibekukan di area stabil, bukan di puncak.
- Metrik tiap tahap dari grupnya: T1 dari G1 (kualitas zona), T2 dari G2 (presisi sinyal per bucket skor), T3 dari G3 (R, MAE/MFE). Setelah semua tahap, uji gabungan memakai kriteria repo: max DD <= 15%, PF >= 1,3, minimal 200 trade per periode, set tetangga juga lolos, uji ulang dengan spread dan slippage lebih buruk.

### 8.3 Protokol data

- Holdout: 3 bulan terakhir tidak disentuh sampai ada satu kandidat final. Label split (IS, OOS, holdout) diberikan oleh `ingest.py` berdasarkan tanggal, bukan oleh EA.
- Jumlah set yang diuji (`n_trials`) dicatat di manifest walk-forward dan dilaporkan bersama hasil.
- Perbaikan logika tidak boleh berdasarkan trade OOS atau holdout; analisis trade rugi hanya dari IS.
- Pooling antar-run wajib memakai `compatibility_key` yang sama untuk metrik terkait; perbedaan `logic_hash` atau `constants_hash` tetap melarang penggabungan dalam satu seleksi.

### 8.4 Kontrol perubahan

| Perubahan | Versi EA | Skema CSV | Data lama | Validasi ulang |
|---|---|---|---|---|
| Ganti nilai .set dalam rentang | tetap | tetap | valid, param_hash baru | walk-forward tingkat terkait |
| Ubah konstanta terkunci | minor | tetap | tidak digabung | penuh |
| Ubah logika modul | minor atau major | bila perlu | tidak digabung | penuh + skenario uji |
| Tambah kolom log saja | patch | minor | valid | tidak perlu |
| Ubah arti atau hapus kolom | minor | major | ditolak ingest sampai diperbarui | ingest saja |

#### Identitas hash dan run (keputusan G-22, disetujui 2026-12-20)

Identitas berikut memiliki satu fungsi masing-masing dan wajib memakai serialisasi kanonik berversi. Manifest mesin yang memuat daftar field, urutan, format, dan sumber setiap nilai harus menjadi artefak kontrak bersama MQL5 dan Python.

| Identitas | Isi normatif | Fungsi |
|---|---|---|
| `param_hash` | Hanya vektor lengkap parameter optimasi yang telah dikanonisasi | Identitas parameter; tidak berubah hanya karena versi patch EA berubah |
| `constants_hash` | Manifest seluruh konstanta yang memengaruhi perilaku, dengan klasifikasi eksplisit | Identitas konstanta strategi |
| `logic_hash` | Manifest berversi atas source/kontrak logika strategi dan build input relevan | Identitas generasi logika trading |
| `run_fingerprint` | Komposit `param_hash`, `constants_hash`, `logic_hash`, versi/build EA, versi fractal, versi skema, dan provenance runtime terpilih | Identitas konfigurasi/build run secara tepat |
| `compatibility_key` | Dimensi kompatibilitas yang ditetapkan satu kali dalam spesifikasi dataset | Menentukan apakah run boleh dipool untuk metrik tertentu |
| `run_key` | Komposit `run_fingerprint`, `compatibility_key`, interval data yang tepat, dan mode pengujian | Identitas satu eksekusi run dan pencegah duplikasi |

Dimensi `compatibility_key` wajib mencakup: simbol dan fingerprint spesifikasi simbol; model tester, mode optimasi/forward/visual, dan execution mode; sumber, cakupan, kualitas, gap, dan jenis data historis; asumsi spread, komisi, swap, dan slippage; mata uang/jenis akun, deposit awal, leverage, dan konfigurasi margin relevan; SHA-256/sumber/versi file berita; identitas risk policy dan mode yang memengaruhi perilaku; serta identitas fractal/indikator dan interpretasi skema CSV bila relevan terhadap metrik. EA patch version tetap dicatat di `run_fingerprint`/provenance. Perubahan patch yang hanya mengubah logging atau skema tidak otomatis membuat run yang perilakunya identik menjadi tidak kompatibel; perubahan logika harus mengubah `logic_hash`.

Presisi parameter memakai representasi scaled-integer dengan skala tetap per parameter. Keputusan pemilik 2026-12-21 (ADR-002-A07) menetapkan skala: FractalLeftH1=1, FractalRightH1=1, FractalLeftM5=1, FractalRightM5=1, MinSwingH1Atr=10, MinSwingM5Atr=100, BreakBufferAtr=100, ScoreThreshold=1, MinRR=10, SLBufferAtr=100, NewsSLFactor=10. Format hash adalah GS-PARAM-HASH-V2; payload hanya memuat 11 parameter tersebut dalam urutan kanonik dan nilai double ditulis sebagai integer hasil skala. MQL5 menghitung value × scale lalu menerima hasil hanya bila jarak bit-pattern IEEE-754 binary64 ke integer terdekat tidak lebih dari 1 ULP. Python mem-parsing token .set sebagai Decimal, mengubah ke binary64, lalu menerapkan perkalian dan aturan 1-ULP yang sama. Nilai invalid/non-finite, integer pecahan, nilai di luar batas signed-64-bit, atau nilai lebih dari 1 ULP dari integer skala ditolak; tidak ada pembulatan desimal atau epsilon tetap. Konstanta, versi EA/fractal, InpHistorySource, dan InpTesterModel tidak masuk param_hash. Detail normatif dan uji parity ada di docs/amendments/ADR-002-A07-parameter-scale-and-ULP.md.

Jika konstanta perilaku belum seluruhnya disetujui, `constants_hash` boleh berstatus `PROVISIONAL` hanya untuk provenance/debugging. Run dengan hash provisional dilarang dipakai untuk seleksi optimasi, pooling komparatif, atau klaim kandidat final. Setiap konstanta `GS_*` harus diklasifikasikan sebagai behavior-affecting atau telemetry/build-only; setiap konstanta behavior-affecting harus tertaut ke keputusan ADR yang disetujui. Konstanta telemetry/build-only harus dicatat eksplisit dan dikecualikan dari hash perilaku kecuali disetujui lain.

Run hanya boleh dipool jika `compatibility_key` cocok untuk metrik yang dinilai; run dengan `logic_hash` atau `constants_hash` berbeda tidak boleh digabung dalam satu seleksi. Serialisasi `compatibility_key` harus identik di MQL5 dan Python.

## 9. Rencana batch

| Batch | Isi | CSV | Selesai bila |
|---|---|---|---|
| B0 Fondasi | Types lengkap, struct Config, Utils, kerangka Clock, CsvWriter + config_snapshot + run_manifest, `#include` per modul, skrip lint dependensi, CI (compile, lint, pytest), rapikan repo (hapus zip dan folder ganda, satu sumber VERSION) | G0 | compile bersih; lint lolos; param_hash MQL5 sama dengan Python untuk 5 contoh .set |
| B1 Akun dan waktu | AccountProfile, broker-profile/time adapter, logical-symbol mapping, Clock, broker/symbol session schedule, dated exceptions, cross-broker validation | - | skenario 6 dan 8; uji tanggal DST dan acceptance matrix ARCH-01/A08 lintas broker |
| B2 Pivot | PivotFractal, PivotReader, kontrak buffer indikator, embedding | - | hasil identik antara grafik dan tester (tanpa repaint); label HH/HL/LH/LL benar pada data contoh |
| B3 Zona dan mode | ZoneEngine, ModeSwitch | G1 zones | skenario 1; transisi hanya maju; zone_id sama antar run |
| B4 Sinyal (SIGNAL_ONLY) | ScoreM30, StructureM5, PatternM5, SignalBuilder; input mode eksekusi SIGNAL_ONLY | G2 signals | skenario 9; tiap sinyal ditolak punya alasan; distribusi alasan wajar pada backtest 12 bulan |
| B5 Filter dan risiko | SessionFilter, SpreadFilter, NewsFilter, EquityGuard, LotCalculator, RiskGate | G4 equity_log | seluruh matriks 5.5 lulus di test script; skenario 6, 8, dan bagian gate skenario 7 dan 10 |
| B6 Eksekusi | OrderExecutor, BasketManager, ExitManager | G3 baskets, orders | skenario 1-10 lulus; 0 pelanggaran invariant di backtest 12 bulan |
| B7 Pipeline Python | ingest (validasi major/minor, gabung ID, label split), walkforward bertahap, make_set | - | pytest nyata (bukan placeholder); ingest menolak skema major asing |
| B8 Optimasi dan forward | T1a -> T1b -> T2 -> T3 -> uji gabungan; demo forward 4 minggu; live lot minimum | - | kriteria 8.2 lolos pada OOS dan holdout |

Aturan batch:

- Satu cabang dan satu issue per batch; batch berikutnya mulai setelah Selesai-bila terpenuhi.
- Batch tidak mengubah kontrak batch sebelumnya kecuali lewat amandemen ADR.
- Modul batch yang belum ada diganti stub yang mengembalikan nilai netral, sehingga EA selalu bisa dikompilasi.
- Tiap batch menambah test script di `MQL5/Scripts/GoldScalper/Tests` dan memetakan skenario di `tests/scenarios.md`.
- Perubahan dari roadmap lama: CsvWriter pindah ke B0 dan logging dipecah per batch; ditambah mode SIGNAL_ONLY agar logika sinyal teruji sebelum order; pipeline Python jadi batch sendiri.

## 10. Invariant runtime

1. Maksimal satu basket aktif per simbol, tidak ada basket arah lawan.
2. Mode basket tidak berubah selama hidupnya.
3. Status zona hanya maju: UTUH -> TERTEMBUS -> INVALID, atau UTUH -> INVALID.
4. Status zona dan mode berubah hanya di langkah T2.
5. Order dibuka hanya dengan GateDecision approved dan request_hash cocok.
6. Satu SL bersama; SL hanya bergerak ke arah proteksi.
7. Risiko terealisasi basket tidak melebihi 3% x pengali.
8. Pembatalan pending selalu diproses sebelum fill pada tick yang sama.
9. Guard tidak pernah menolak close atau modify protektif.
10. Penulisan log tidak mengubah state; kegagalan hanya menaikkan log_errors.
11. Pivot, skor, dan pola hanya membaca bar close (indeks 1).
12. Identitas broker/server, timezone/offset/DST, nama simbol, spesifikasi kontrak, dan jadwal dari satu broker tertentu tidak boleh menjadi asumsi universal atau default lintas broker.
13. Fakta broker/simbol yang diperlukan untuk exposure baru harus berasal dari runtime atau profil yang tervalidasi; metadata UNKNOWN/INVALID tidak boleh diganti dengan tebakan, sedangkan proteksi posisi EA yang sudah terbuka tetap berjalan bila operasi platform aman dan valid tersedia.

Build debug memakai ASSERT; build live mencatat event invariant_violation dan masuk mode aman (blok entry baru, exit tetap jalan).

## 11. Ringkasan status keputusan dan item terbuka

Bagian ini adalah indeks non-normatif, bukan tempat menetapkan default sementara. Status dan teks keputusan G-01 sampai G-30 mengikuti `docs/decisions/strategy-decision-register.md`; keputusan yang telah disetujui hanya mengikat sesuai teks normatif pada ADR-002 dan riwayat inkorporasinya.

### Keputusan yang telah diinkorporasikan — keputusan A09/A10/A11 tanggal 2026-12-24

- **G-02 / A09 — INCORPORATED:** trading-day berbasis UTC dengan batas inklusif 00:00:00 UTC; konversi waktu server memakai profil historis tervalidasi; swap rollover terpisah.
- **G-06 / A10–A11 — INCORPORATED:** London/New York weekday union; absolute spread cap 0.30 USD/troy ounce untuk semua simbol gold yang didukung setelah normalisasi mata uang dan satuan massa; native points dihitung dari spread native dibagi `SYMBOL_POINT`; setiap points-equivalent cap harus dikonversi kembali ke native quote-price units terlebih dahulu; relative spread <= 0.25 ATR_M5 hanya jika G-01 valid; projected margin level >= 300%; equality diterima; data wajib yang tidak valid menghasilkan UNKNOWN dan memblokir exposure baru.
- **G-21 / A09–A11 — INCORPORATED:** pre-break block pada waktu lebih awal antara Jumat 19:00 UTC dan 60 menit sebelum final session close tervalidasi; perlakuan Friday CLOSED/holiday/early close dan continuous-symbol. **Catatan supersession:** A11's earlier DAILY_FLATTEN accounting wording is historical and is not a complete F-02 formula; A12 supersedes/refines that accounting basis. For current DAILY_FLATTEN accounting, refer to F-02/A12 and the Whole OP Net P/L formula in §5.5 below. F-01 MIXED/UNKNOWN ownership prohibits aggregate netting-position close/modify regardless of accounting result.
- **ARCH-01 / A08 — INCORPORATED:** portabilitas lintas broker dengan Exness sebagai sampel, bukan batas dukungan.

### Keputusan yang telah diinkorporasikan — F-01/F-02 melalui A12 (APPROVED, 2026-12-25)

- **F-01 / ARCH-02 / A12 — INCORPORATED:** akun netting memerlukan exclusive GoldScalper ownership per managed symbol; MIXED/UNKNOWN fail-closed, tanpa close/modify aggregate position dan dengan perlindungan broker-side tetap.
- **F-02 / G-21 / A12 — INCORPORATED:** satu-satunya formula normatif DAILY_FLATTEN adalah Whole OP Net P/L pada §5.5: Realized Trade P/L + Remaining Floating P/L + Realized Swap + Current Position Swap + Attributable Commissions + Attributable Fees. Realized partial-exit P/L dan realized swap wajib masuk; setiap komponen dihitung tepat satu kali. A11 tetap histori, bukan formula alternatif.

### Keputusan yang tetap OPEN

G-01, G-03–G-05, G-07–G-13, G-15–G-20, dan G-23–G-30 tetap mengikuti status dan ruang lingkup masing-masing dalam Strategy Decision Register. Jangan menyimpulkan default dari ringkasan ini. Secara khusus, G-01 tetap menjadi prasyarat aktivasi relative spread ATR_M5.

Tidak ada teks pada bagian ini yang mengubah keputusan Owner, parameter, optimizer ranges/steps, locked parameter inventory v0.1, atau CSV schema.

## 12. Riwayat amandemen

| Tanggal | Bagian | Perubahan | Alasan |
|---|---|---|---|
| 2026-12-19 | semua | Versi awal | Hasil audit keterhubungan repo 0.1.0-skeleton |
| 2026-12-19 | §13 | Menambahkan register amandemen dan tautan spesifikasi turunan; tidak mengubah aturan strategi | Menjaga traceability dan satu sumber normatif sambil menunggu audit/persetujuan pemilik strategi |
| 2026-12-20 | §13 | Menambahkan daftar A05 (hash identity) dan A06 (CSV schema) sebagai proposal; tidak mengubah definisi normatif §7/§8.4 | Menangani AR-06/CV-08 tanpa mengadopsi keputusan pemilik |
| 2026-12-20 | §8.3–§8.4, §12–§13 | Mengadopsi hierarki `param_hash`, `constants_hash`, `logic_hash`, `run_fingerprint`, `compatibility_key`, dan `run_key`; menetapkan prinsip scaled-integer/reject-excess-precision serta batas penggunaan hash provisional | Persetujuan pemilik G-22; skala numerik per parameter tetap OPEN sampai inventaris parameter selesai |
| 2026-12-21 | §5.3, §12–§13 | Menginkorporasikan keputusan G-14: candle M5 yang close bersamaan dengan pembukaan jendela tidak dihitung; bar 1 adalah candle pertama yang close setelah timestamp pembukaan; bar 12 tetap dievaluasi sebelum WINDOW_EXPIRED | Persetujuan eksplisit Owner atas Pilihan B; tidak mengubah jumlah 12 bar, aturan pola, atau ambang skor |
| 2026-12-21 | §8.4, §12–§13 | Menetapkan skala per parameter, hash GS-PARAM-HASH-V2, payload 11 parameter saja, dan toleransi representasi binary64 maksimum 1 ULP | Persetujuan eksplisit Owner atas skala kandidat inventaris dan pendekatan ULP; tidak mengubah inventory v0.1, rentang, step optimizer, atau aturan strategi |

| 2026-12-23 | §7.2, §12–§13 | param_hash_version menjadi kolom terakhir pada kedua file G0; schema 1.1 dipertahankan dan file/header dipisah menurut versi | Persetujuan Owner atas remediasi PR #6; penambahan append-only mengikuti aturan major/minor yang berlaku |
| 2026-12-24 | §3.4, §9 (B1), §10, §12–§13 | Menginkorporasikan ARCH-01/A08: GoldScalper EA lintas broker; Exness hanya sampel; broker/time/symbol/session facts wajib runtime atau profil tervalidasi; unknown profile fail-closed untuk exposure baru; acceptance B1 lintas broker | Persetujuan eksplisit Project Owner atas persyaratan portabilitas lintas broker; tidak menutup G-02/G-06/G-21 dan tidak mengotorisasi source implementation |
| 2026-12-24 | §4.1, §5.5, §12–§13 | Mencatat G-02/G-21 melalui A09: basis trading-day UTC, session union dan Friday entry/flatten policy; G-06 partial saat itu kemudian diselesaikan oleh A10 | Persetujuan eksplisit Owner atas G-02/G-21; G-06 numeric/default subdecisions dicatat terpisah melalui A10 |
| 2026-12-24 | §5.5, §11–§13 | Menyelesaikan G-06 melalui A10: absolute spread cap 0.30 USD/oz untuk XAUUSD berkuotasi USD (points diturunkan dari SYMBOL_POINT aktif), relative cap <= 0.25 ATR_M5 bila G-01 valid, projected margin level >= 300%, equality diterima, serta fail-closed untuk data ATR/konversi/OrderCheck tidak valid | Persetujuan eksplisit Project Owner atas default baseline pengujian dan aturan batas; G-01 tetap OPEN secara terpisah |
| 2026-12-24 | §5.5, §12–§13 | Menginkorporasikan A11 untuk F-01/F-02/F-03/F-06/F-08: early pre-break trigger; Friday CLOSED/holiday/early-close dan continuous-symbol handling; weekday session eligibility; DAILY_FLATTEN menutup net-loss atau UNKNOWN; normalisasi gold spread per mata uang dan satuan massa ke USD/oz | Persetujuan eksplisit Project Owner atas lima remediasi audit; tidak mengubah G-09 atau parameter/CSV schema |
| 2026-12-25 | §5.5, §11–§13 | Menginkorporasikan ADR-002-A12: exclusive symbol ownership untuk akun netting; fail-closed MIXED/UNKNOWN tanpa close/modify posisi agregat; whole-OP lifecycle P/L termasuk realized partial exits, floating remainder, realized/current swap, commissions dan fees tepat satu kali | Persetujuan final Project Owner atas F-01/F-02; A11 dipertahankan sebagai catatan historis; dokumentasi/test-design only |

## 13. Register amandemen dan status proposal

ADR-002 tetap menjadi satu-satunya sumber normatif arsitektur. Dokumen di `docs/amendments/` adalah rekaman proposal yang dapat ditelusuri; isi proposal belum mengubah aturan strategi sampai disetujui pemilik strategi dan dimasukkan ke bagian normatif ADR-002.

| Dokumen | Temuan | Ruang lingkup | Status |
|---|---|---|---|
| ADR-002-A01 | L-01, L-02, L-10, L-11, L-12 | kepemilikan keputusan, sinyal vs entry attempt, T5, pemetaan alasan, tipe bersama | Proposed |
| ADR-002-A02 | L-03, L-04, L-06 | jendela konfirmasi, touch counter, geometri/state zona | Partially incorporated — G-14 approved and incorporated; remaining A02 scope Proposed |
| ADR-002-A03 | L-08, L-09, L-13 | exit vs modify, state per OP, fill/cancel/skip | Proposed |
| ADR-002-A04 | L-05, L-07 | kepemilikan DD, pemisahan Friday entry block dan flatten | Proposed |
| ADR-002-A05 | AR-06, BC-01..BC-04, CV-04 | identitas hash, precision, compatibility key | Incorporated; numeric details superseded by A07 |
| ADR-002-A07 | G-22 / BC-01 | skala parameter, canonicalisasi binary64 1 ULP, payload GS-PARAM-HASH-V2 | Approved and incorporated 2026-12-21 |
| ADR-002-A08 | ARCH-01 | portabilitas lintas-broker, Exness sebagai sampel, runtime/profile discovery, symbol mapping, broker-specific sessions, fail-closed unknown profile, cross-broker acceptance | Approved and incorporated 2026-12-24 |
| ADR-002-A09 | G-02, G-06 (initial partial), G-21 | UTC trading-day boundary; London/New York union session and initial spread/margin measurement decisions; Friday entry-block, broker-symbol flatten and DAILY_LOCK losing-OP basis | Superseded for G-06 completion by A10; G-02/G-21 remain incorporated (2026-12-24) |
| ADR-002-A10 | G-06 | Absolute spread cap 0.30 USD/oz; relative cap 0.25 ATR_M5 conditional on G-01; projected margin level minimum 300%; inclusive boundaries | Approved and incorporated 2026-12-24 |
| ADR-002-A11 | F-01/F-02/F-03/F-06/F-08 (G-06/G-21) | Earlier pre-break entry-block trigger; Friday CLOSED and dated early-close handling; weekday sessions; DAILY_FLATTEN closes net-loss or UNKNOWN OPs; gold mass-unit + quote-currency normalization to USD/oz | Approved and incorporated 2026-12-24; preserved as historical evidence |
| ADR-002-A12 | F-01/F-02 | Netting-account exclusive symbol ownership and whole-OP lifecycle P/L reconstruction; supersedes/refines earlier F-01/F-02 treatment for the 2026-12-25 PR #8 Owner Decision Pack | Approved and incorporated 2026-12-25 |
| ADR-002-A06 | AR-04/05/06, CV-01..CV-05, CV-08/09 | event families, counterfactual, dataset/run provenance, major schema proposal | Proposed |

Keputusan G-01 sampai G-30 dicatat pada `docs/decisions/strategy-decision-register.md`. Daftar itu non-normatif; status setiap item mengikuti persetujuan eksplisit pemilik. Keputusan arsitektur di luar G-01 sampai G-30 dicatat terpisah pada bagian Architecture Decisions di register yang sama. G-22 disetujui pada 2026-12-20 untuk hierarki identitas; skala numerik dan aturan 1-ULP disetujui serta diinkorporasikan melalui A07 pada 2026-12-21. ARCH-01/A08 diinkorporasikan pada 2026-12-24; G-02/A09, G-06/A10–A11, dan G-21/A09–A11 diinkorporasikan pada 2026-12-24; F-01/F-02/A12 diinkorporasikan pada 2026-12-25. G-01 tetap OPEN secara terpisah dan menjadi prasyarat aktivasi relative spread berbasis ATR. `docs/open-items.md` adalah indeks ringkas menuju register tersebut.

Spesifikasi evaluasi CSV berada di `docs/evaluation/`; kontrak coding B0 dan roadmap berada di `docs/coding/`; proses governance dan audit tercatat di `docs/governance/` dan `docs/audit/`. Dokumen turunan tersebut tidak boleh mengalahkan ADR-002. Jika ditemukan konflik, hentikan implementasi terkait dan amandemen ADR-002 terlebih dahulu.

Amandemen hanya boleh berstatus INCORPORATED setelah teks normatifnya hadir di bagian terkait ADR-002 dan riwayat di bawah mencatat tanggal, bagian, perubahan, dan alasan. Status Proposed pada ADR-002 tetap berlaku sampai seluruh persetujuan dan audit yang diperlukan selesai.
