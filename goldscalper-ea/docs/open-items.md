# Keputusan Terbuka — ADR-002 §11

Daftar ini menggantikan item lama yang tidak sinkron. Keputusan berikut belum boleh dianggap final tanpa konfirmasi eksplisit dan/atau amandemen ADR-002.

1. **Batas zona dari pivot:** rumus belum ditetapkan. Usulan ADR-002: pivot sebagai tepi luar; tebal zona = z x ATR H1; nilai z ditetapkan sebagai konstanta awal, bukan hasil optimasi.
2. **Jendela konfirmasi:** 12 bar M5 sejak skor M30 lolos ambang.
3. **OP1:** market order pada tick pertama setelah close M5 sinyal; sinyal kedaluwarsa pada close M5 berikutnya.
4. **Rugi harian:** DAILY_LOCK 5% dihitung dari ekuitas awal hari terhadap ekuitas saat ini termasuk floating.
5. **Lot di bawah minimum:** ditolak LOT_BELOW_MIN, tidak dibulatkan naik.
6. **SESSION_OFF:** tidak menutup posisi terbuka; aturan Jumat tetap melakukan penutupan sesuai jadwal.
7. **Zona di luar empat teratas:** dihapus kecuali masih memiliki basket/pending aktif.
8. **Touch zona:** dihitung maksimal sekali per bar H1.
9. **Snapshot risiko:** ekuitas dasar dan pengali DD dibekukan saat basket dibuat, termasuk perhitungan OP2/OP3.
10. **Telemetry:** nilai awal `log_floor` skor 25 dan definisi `tolerance_used` perlu dipastikan sebelum skema v1.0 dikunci.

Di luar daftar di atas, parameter sesi/broker dan validasi bobot skor harus mengikuti ADR-002 serta diuji pada broker/data target. Jangan memindahkan item lama kembali menjadi keputusan final tanpa amandemen ADR-002.