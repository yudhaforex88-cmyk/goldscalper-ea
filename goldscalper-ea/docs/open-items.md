# Keputusan Terbuka — Indeks ADR-002

**Status:** Non-normatif. ADR-002 adalah sumber aturan tunggal.  
**Register lengkap:** decisions/strategy-decision-register.md  
**Cakupan register:** G-01 sampai G-30. ARCH-01/A08 lintas-broker APPROVED dan diinkorporasikan pada 2026-12-24. G-02 (UTC 00:00:00) dan G-21 (Friday close/Daily-Lock losing-OP policy) APPROVED serta diinkorporasikan melalui A09 pada 2026-12-24. G-06 telah APPROVED dan diinkorporasikan melalui A10: absolute spread cap 0.30 USD/oz untuk XAUUSD berkuotasi USD (points diturunkan dari SYMBOL_POINT), relative cap <= 0.25 ATR_M5 bila G-01 valid, projected margin level >= 300%, equality diterima, dan data invalid fail-closed. G-22 identity hierarchy APPROVED pada 2026-12-20; skala per parameter dan aturan binary64 maksimum 1 ULP disetujui serta diinkorporasikan melalui ADR-002-A07 pada 2026-12-21. G-14 APPROVED dan diinkorporasikan ke ADR-002 §5.3 pada 2026-12-21. Item lainnya mengikuti status di register.

Setiap keputusan harus memiliki pemilik, teks keputusan, tanggal persetujuan, bukti, dan referensi bagian ADR-002. APPROVED belum sama dengan INCORPORATED. Tidak boleh ada nilai default yang diinferensikan dari kode, fixture, parameter lama, atau usulan audit.

## Pokok keputusan yang masih terbuka
- G-01, G-03–G-05: ATR, geometri zona, TP/BE/R, dan komponen skor M30 masih OPEN. G-02 dan G-06 telah INCORPORATED; G-21 juga telah INCORPORATED. G-01 tetap menjadi prasyarat terpisah untuk mengaktifkan relative spread berbasis ATR.
- G-07–G-12: request_hash/slippage, tolerance_used, cashflow dan equity peak/day-start, retensi counter zona, INVALID lock, unit sampel OP/basket.
- G-13, G-15–G-18: DD tier/histeresis, T5 retry/gap, orientasi/ranking zona, touch pada pivot bar, definisi pola M5. G-14 telah APPROVED dan diinkorporasikan: candle M5 yang close bersamaan dengan trigger M30 dikecualikan; candle pertama yang close setelah trigger adalah bar 1; bar 12 termasuk dan dievaluasi sebelum expiry.
- G-19–G-20: pending saat terminal event, partial fill/retry/skip. G-21 Friday/daily flatten semantics telah APPROVED dan diinkorporasikan melalui A09. G-22 hash identity and numeric scales approved and incorporated via A05/A07. G-23–G-24: counterfactual protocol dan research-risk mode.
- G-25–G-30: statistical criteria, absolute holdout/embargo/state reset, MT5 optimizer pass accounting, log_floor boundary, MinRR owner/stage, shared TradePlan/ExitManager formula contract.

## Governance
Temuan auditor bukan keputusan strategi. A01–A04 dan A06 tetap non-normatif untuk lingkup yang belum disetujui; A05/A07 untuk G-22 telah diinkorporasikan ke ADR-002 §8.4; A08 untuk ARCH-01 (portabilitas lintas-broker) telah diinkorporasikan ke ADR-002 §3.4, §9 (B1), dan §10; A09 untuk G-02 dan G-21 telah diinkorporasikan ke ADR-002 §4.1 dan §5.5; A10 menyelesaikan G-06 dan menginkorporasikan batas spread 0.30 USD/oz, relative 0.25 ATR_M5 conditional G-01, margin level 300%, equality boundaries, dan fail-closed invalid-data behavior. Bila satu keputusan lain disetujui, catat dahulu di register dan amandemen ADR-002; baru setelah itu perubahan coding/schema dapat direncanakan.
## Keputusan arsitektur terpisah

ARCH-01/A08 tentang portabilitas lintas-broker telah disetujui dan diinkorporasikan ke ADR-002 §3.4. Ini adalah keputusan arsitektur, bukan keputusan strategi G-series. Semua status G-01 sampai G-30 tetap mengikuti register lengkap.
