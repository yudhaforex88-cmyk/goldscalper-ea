# Pipeline Evaluasi dan Optimasi (Python offline)

Pipeline ini terpisah dari EA dan indikator. MT5 Strategy Tester menjalankan backtest historis; EA + PivotFractal merekam telemetry CSV; Python memvalidasi dan menilai dataset; hasil seleksi dapat menghasilkan kandidat file `.set`.

## Alur kerja

```
MT5 Strategy Tester (target data awal 3-5 tahun)
    -> EA + PivotFractal telemetry
    -> CSV mentah (G0-G4)
    -> ingest.py (validasi skema, provenance, join ID, split tanggal)
    -> evaluasi / walkforward.py
    -> make_set.py
    -> kandidat .set
    -> validasi ulang Strategy Tester + forward test
```

Dataset harus mencakup sinyal diterima dan ditolak beserta alasan, bukan hanya transaksi. Catat parameter EA dan indikator, versi, run_id, param_hash, logic_hash, constants_hash, fractal_version, periode dan kualitas data. Jangan gabungkan dataset dengan logic_hash atau constants_hash berbeda.

EA tidak pernah mengubah parameternya sendiri saat live. Kandidat .set bukan persetujuan untuk deploy live.

## Hash parameter kanonik (B0)

Hash memakai SHA-256 atas payload UTF-8 kanonik; urutan dan presisi ditetapkan di docs/param-hash.md. Python dan skrip MT5 berbagi lima golden fixture.

```bash
python tools/param_hash.py tests/fixtures/param_hash/case_01.set
python -m pytest -q
python scripts/lint_includes.py
```

## Perintah

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS: source .venv/bin/activate
pip install -r tools/requirements.txt
python tools/ingest.py --input <folder-csv> --out out/clean
python tools/walkforward.py --data out/clean --is-months 6 --oos-months 1
python tools/make_set.py --selection out/selection.json --out presets/
```

Skema dan metrik seleksi mengikuti `docs/adr-002-alur-logika.md`, `docs/csv-schema.md`, dan `docs/parameters.md`. Holdout tiga bulan terakhir tidak digunakan sampai kandidat final.