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

## Legacy parameter hash (B0)

Implementasi hash parameter dimigrasikan ke GS-PARAM-HASH-V2 sesuai ADR-002 §8.4 dan ADR-002-A07. Sumber tunggal skala dan lima parity vector adalah src/MQL5/Include/GoldScalper/Config/ParamHashContract.mqh; Python memuat kontrak tersebut, dan skrip MQL5 meng-include file yang sama. V1 tetap dicatat sebagai perilaku legacy untuk reproduksibilitas; V2 hanya memuat 11 optimized parameters dan memakai skala per parameter serta aturan binary64 maksimum 1 ULP. Verifikasi CI dan MetaEditor tetap merupakan gerbang terpisah.

Python `read_set` mendukung UTF-8 (dengan atau tanpa BOM) dan UTF-16 LE dengan BOM, serta menolak encoding yang tidak didukung/invalid. Untuk 11 optimized parameters, duplicate key—termasuk pengulangan key yang sama dan alias/canonical collision—ditolak sebagai parse error sesuai DEC-05 (APPROVED 2026-12-21). Hanya 11 optimized parameters dan dua input provenance yang dikenal (`InpHistorySource`, `InpTesterModel`) yang diterima; input provenance tidak masuk ke vektor `param_hash`. Assignment key lainnya ditolak sesuai DEC-06 (APPROVED 2026-12-21). Sesuai DEC-04 (APPROVED 2026-12-21), step hanya divalidasi saat membangun atau memvalidasi optimizer grid; `read_set` tidak menolak nilai `.set` hanya karena off-grid dan tidak membulatkannya. Lima fixture saat ini adalah golden test fixtures; belum diverifikasi sebagai lima ekspor asli dari MT5.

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