# Roadmap Pembangunan

Satu cabang `feature/*` dan satu issue per tahap. Tahap berikutnya dimulai setelah skenario
uji tahap sebelumnya lolos.

- [ ] 1. Core + Account + Clock (TimeGMT, DST London/NY, deteksi cent/ECN)
- [ ] 2. PivotFractal + PivotReader (tanpa repaint, label HH/HL/LH/LL)
- [ ] 3. ZoneEngine + ModeSwitch (status zona, lock, 4 zona terdekat)
- [ ] 4. ScoreM30 + PatternM5 + SignalBuilder (dua profil skor)
- [ ] 5. Filters (spread dinamis, news, sesi, Jumat)
- [ ] 6. EquityGuard + LotCalculator + RiskGate (pengali DD, DAILY_LOCK, margin)
- [ ] 7. OrderExecutor + BasketManager + ExitManager (OP2/OP3 virtual, BE, TP, overlay)
- [ ] 8. Logging (CSV v1.0) + pipeline Python (ingest, walk-forward, make_set)
