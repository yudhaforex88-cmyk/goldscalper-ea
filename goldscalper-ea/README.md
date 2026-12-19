# GoldScalper EA (MT5, XAUUSD)

EA scalping emas berbasis **zona swing H1** dengan dua mode entry (**Bounce** dan **Trend**),
konfirmasi skor M30 dan pola M5, basket maksimal 3 OP dengan 1 SL bersama, compounding
dengan batas risiko 3% per basket, serta pencatatan CSV untuk optimasi offline.

> Status: **SKELETON**. Belum ada logika. Desain lengkap ada di `docs/`.
> Prinsip utama: satu sumber kebenaran (status zona menentukan mode), satu pintu order (`RiskGate`).

## Struktur

```
src/MQL5/                  Source MT5 (struktur sama dengan folder data terminal)
  Experts/GoldScalper/       Entry point EA (hanya orkestrasi)
  Indicators/GoldScalper/    PivotFractal (indikator terpisah, ditanam ke EA)
  Include/GoldScalper/       Modul per lapisan: Config, Core, Account, Market,
                             Signal, Filters, Risk, Trade, Logging
docs/                      ADR, state machine, skema CSV, parameter, roadmap
data/news/                 CSV berita High untuk backtest
presets/                   File .set hasil optimasi yang sudah dikurasi
tools/                     Pipeline Python offline (ingest, walk-forward, make_set)
tests/                     Skenario uji (tester MT5) dan unit test Python
scripts/                   Skrip penghubung repo ke folder data MT5
```

## Mulai

1. Hubungkan `src/MQL5` ke folder data terminal MT5 (symlink, tanpa copy manual):
   - Windows: `scripts/link_to_mt5.ps1 -DataPath "C:\Users\<user>\AppData\Roaming\MetaQuotes\Terminal\<ID>"`
   - Linux/Wine: `scripts/link_to_mt5.sh <path-data-terminal>`
2. Buka `GoldScalper.mq5` di MetaEditor dan compile (F7).
3. Backtest di Strategy Tester (lihat `tests/tester/README.md`).
4. Jalankan pipeline optimasi di `tools/` (lihat `tools/README.md`).

## Aturan dependensi (wajib)

Core -> Account/Market -> Signal -> Filters -> Risk -> Trade -> Logging.
Modul tidak boleh memanggil lapisan di atasnya. Hanya `ModeSwitch` menentukan mode,
hanya `RiskGate` mengizinkan order. Logging tidak pernah memengaruhi keputusan.

## Dokumen

- `docs/architecture.md`: ringkasan ADR-001
- `docs/state-machine.md`: zona, switch mode, sinyal, basket, guard global
- `docs/csv-schema.md`: skema CSV v1.0
- `docs/parameters.md`: parameter optimasi vs terkunci
- `docs/roadmap.md`: urutan pembangunan
- `docs/open-items.md`: keputusan yang masih terbuka
