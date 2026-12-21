> **Status: RINGKASAN TURUNAN — BUKAN SUMBER NORMATIF TERPISAH.** ADR-002 adalah satu-satunya sumber normatif. A01–A04 dan A06 tetap DRAFT/PROPOSED sebagai dokumen utuh. Pada A05, hanya lingkup G-22 yang telah disetujui dan diinkorporasikan; skala numerik per parameter serta toleransi tetap OPEN. Pada A02, hanya keputusan G-14 yang telah disetujui dan diinkorporasikan ke ADR-002 §5.3; lingkup A02 lainnya tetap Proposed. Jika ringkasan ini berbeda atau tertinggal, ikuti ADR-002 dan jangan mulai implementasi dari proposal yang belum disetujui.

# State Machine — Ringkasan ADR-002

Dokumen normatif lengkap adalah ADR-002. Jika ringkasan ini berbeda, ADR-002 yang berlaku.

## Urutan waktu

T0 setiap tick: snapshot tick dan guard bitmask.
T1 hari baru: tulis equity_log kemarin, reset penghitung dan tetapkan ekuitas awal hari.
T2 close H1: PivotReader -> ZoneEngine -> ModeSwitch -> batalkan pending zona INVALID -> catat zones.
T3 close M30: hitung/cache ScoreM30 per zone_id dan bar.
T4 close M5: StructureM5 -> aturan pembatalan pending -> PatternM5 -> SignalBuilder.
T5 tick setelah T4: sinyal yang masih berlaku dan basket IDLE dievaluasi RiskGate; jika approved, buat basket dan buka OP1.
T6 setiap tick: batalkan pending lebih dulu, jalankan exit/proteksi, lalu proses fill pending melalui RiskGate.

Hanya bar yang sudah close (index 1) dipakai untuk pivot, skor, dan pola. H1 diproses sebelum M30/M5.

## Zona dan mode

| Status zona | Mode | Keterangan |
|---|---|---|
| UTUH | BOUNCE | pola balik arah; status/mode dievaluasi hanya saat close H1 |
| TERTEMBUS | TREND | pola searah tembusan |
| INVALID | NONE | pending zona dibatalkan; zona mengikuti lock dan penghapusan ADR-002 |

Transisi zona hanya maju: UTUH -> TERTEMBUS -> INVALID, atau UTUH -> INVALID. Mode basket dikunci selama basket hidup.

## Sinyal

SignalBuilder menghasilkan satu objek Signal dengan keputusan dan alasan. Ia tidak mengirim order dan tidak menilai guard. Kandidat yang ditolak tetap dicatat; taksonomi alasan mengikuti ADR-002 §3.3.

Jendela konfirmasi 12 bar M5 dibuka saat skor M30 lolos. Berdasarkan G-14 (APPROVED 2026-12-21), candle M5 yang close pada timestamp pembukaan yang sama tidak dihitung; bar 1 adalah candle pertama yang close setelah timestamp tersebut. Bar 12 termasuk dan dievaluasi; jika tidak ada pola yang memenuhi syarat setelah evaluasi bar 12, hasilnya WINDOW_EXPIRED.

## Basket dan order

Maksimal satu basket aktif per simbol; tidak ada basket arah lawan. Basket dapat berisi OP1/OP2/OP3 dengan satu SL bersama. OP2/OP3 virtual pending mengikuti syarat struktur, jarak, zona, dan pembatalan pada ADR-002 §5.4.

- Open/fill: wajib melewati RiskGate dan validasi GateDecision/request_hash.
- Close/modify protektif: langsung melalui OrderExecutor tanpa RiskGate.
- Pembatalan pending selalu mendahului fill pada tick yang sama.
- SL hanya bergerak ke arah proteksi.

## Guard

Prioritas: DAILY_LOCK, FRIDAY_CLOSE, NEWS_BLOCK, SESSION_OFF, SPREAD_WIDE, MARGIN_LOW. Efek guard terhadap entry/pending/fill mengikuti ADR-002 §5.5. Guard tidak pernah menolak close atau modify protektif.