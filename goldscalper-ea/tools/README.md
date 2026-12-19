# Pipeline Optimasi (offline)

Alur: EA mencatat CSV -> `ingest.py` memvalidasi skema -> `walkforward.py` -> `make_set.py`.

EA tidak pernah mengubah parameternya sendiri di live.

```
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r tools/requirements.txt
python tools/ingest.py --input <folder csv> --out out/clean
python tools/walkforward.py --data out/clean --is-months 6 --oos-months 1
python tools/make_set.py --selection out/selection.json --out presets/
```

Seleksi: median recovery factor lintas jendela; syarat max DD <= 15%, profit factor >= 1,3,
minimal 200 trade per periode, dan set tetangga juga lolos (lihat `docs/parameters.md`).
