# Data Berita (backtest)

Kalender MQL5 bawaan tidak tersedia di Strategy Tester, jadi backtest memakai CSV ini.
Format (UTC, hanya impact High, relevan USD):

`time_utc,currency,impact,event`

Salin `news_high.sample.csv` menjadi `news_high.csv` lalu isi dari sumber data pilihan Anda,
dan salin ke `MQL5/Files/GoldScalper/news/` pada terminal.
