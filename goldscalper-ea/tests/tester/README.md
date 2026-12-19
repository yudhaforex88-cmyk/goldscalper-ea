# Strategy Tester

- Model: "Every tick based on real ticks" untuk validasi akhir; "1 minute OHLC" hanya untuk iterasi cepat.
- Simbol XAUUSD (nama sesuai broker), periode uji >= 12 bulan, spread: variabel (jangan fixed).
- Simpan konfigurasi .ini di folder ini dengan nama `<tujuan>_<versi>.ini`.
- Hasil CSV di `MQL5/Files/GoldScalper/tester/` diproses oleh `tools/`.
