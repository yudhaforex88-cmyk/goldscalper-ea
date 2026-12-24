# Keputusan Terbuka — Indeks ADR-002

**Status:** Non-normatif. ADR-002 adalah sumber aturan tunggal.  
**Register lengkap:** decisions/strategy-decision-register.md  
**Cakupan register:** G-01 sampai G-30. Keputusan arsitektur ARCH-01/A08 (portabilitas lintas-broker; Exness hanya sampel) APPROVED dan diinkorporasikan pada 2026-12-24; keputusan ini tidak menutup G-02, G-06, atau G-21. G-22 identity hierarchy APPROVED pada 2026-12-20; skala per parameter dan aturan binary64 maksimum 1 ULP disetujui serta diinkorporasikan melalui ADR-002-A07 pada 2026-12-21. G-14 APPROVED dan diinkorporasikan ke ADR-002 §5.3 pada 2026-12-21. Item lainnya mengikuti status di register.

Setiap keputusan harus memiliki pemilik, teks keputusan, tanggal persetujuan, bukti, dan referensi bagian ADR-002. APPROVED belum sama dengan INCORPORATED. Tidak boleh ada nilai default yang diinferensikan dari kode, fixture, parameter lama, atau usulan audit.

## Pokok keputusan yang masih terbuka
- G-01–G-06: ATR, rollover, geometri zona, TP/BE/R, komponen skor M30, sesi/spread/margin.
- G-07–G-12: request_hash/slippage, tolerance_used, cashflow dan equity peak/day-start, retensi counter zona, INVALID lock, unit sampel OP/basket.
- G-13, G-15–G-18: DD tier/histeresis, T5 retry/gap, orientasi/ranking zona, touch pada pivot bar, definisi pola M5. G-14 telah APPROVED dan diinkorporasikan: candle M5 yang close bersamaan dengan trigger M30 dikecualikan; candle pertama yang close setelah trigger adalah bar 1; bar 12 termasuk dan dievaluasi sebelum expiry.
- G-19–G-24: pending saat terminal event, partial fill/retry/skip, Friday/daily flatten semantics, G-22 hash identity and numeric scales (approved and incorporated via A05/A07), counterfactual protocol, research-risk mode.
- G-25–G-30: statistical criteria, absolute holdout/embargo/state reset, MT5 optimizer pass accounting, log_floor boundary, MinRR owner/stage, shared TradePlan/ExitManager formula contract.

## Governance
Temuan auditor bukan keputusan strategi. A01–A04 dan A06 tetap non-normatif untuk lingkup yang belum disetujui; A05/A07 untuk G-22 telah diinkorporasikan ke ADR-002 §8.4; A08 untuk ARCH-01 (portabilitas lintas-broker) telah diinkorporasikan ke ADR-002 §3.4, §9 (B1), dan §10. Bila satu keputusan lain disetujui, catat dahulu di register dan amandemen ADR-002; baru setelah itu perubahan coding/schema dapat direncanakan.
## Keputusan arsitektur terpisah

ARCH-01/A08 tentang portabilitas lintas-broker telah disetujui dan diinkorporasikan ke ADR-002 §3.4. Ini adalah keputusan arsitektur, bukan keputusan strategi G-series. Semua status G-01 sampai G-30 tetap mengikuti register lengkap.
