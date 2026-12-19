# Keputusan Terbuka — Indeks ADR-002

**Status:** Non-normatif. ADR-002 adalah sumber aturan tunggal.  
**Register lengkap:** [strategy-decision-register.md](decisions/strategy-decision-register.md)

Semua keputusan G-01 sampai G-12 dalam register tetap **OPEN**. Tidak ada default yang boleh diinferensikan dari contoh kode, nilai fixture, parameter lama, atau usulan audit. Status APPROVED baru dapat berubah menjadi INCORPORATED setelah teks keputusan dimasukkan ke bagian normatif ADR-002 dan dicatat dalam riwayat amandemen.

## Item yang sebelumnya tercatat pada §11

1. **Batas zona dari pivot:** rumus belum ditetapkan. Usulan pivot sebagai tepi luar dan tebal zona berbasis ATR H1 belum menjadi keputusan.
2. **Jendela konfirmasi:** 12 bar M5 tercatat di ADR-002; identitas window, bar pertama yang dihitung, pembatalan, dan aturan re-open masih perlu dipastikan.
3. **OP1:** market order pada tick pertama setelah close M5 dan masa berlaku sampai close M5 berikutnya; definisi bar_time/retry perlu disetujui.
4. **Rugi harian:** DAILY_LOCK 5% dihitung dari ekuitas awal hari terhadap ekuitas saat ini termasuk floating; rollover/timezone tetap perlu keputusan G-02.
5. **Lot di bawah minimum:** ditolak LOT_BELOW_MIN, tidak dibulatkan naik.
6. **SESSION_OFF:** tidak menutup posisi terbuka; aturan Friday flatten terpisah perlu spesifikasi broker.
7. **Zona di luar empat teratas:** dihapus kecuali masih memiliki basket/pending aktif; counter saat keluar/masuk ranking tercatat pada G-10.
8. **Touch zona:** dihitung maksimal sekali per bar H1; apakah counter dicap atau tidak perlu mengikuti keputusan A02 yang belum disetujui.
9. **Snapshot risiko:** ekuitas dasar dan pengali DD dibekukan saat basket dibuat, termasuk perhitungan OP2/OP3.
10. **Telemetry:** nilai awal log_floor 25 dan definisi tolerance_used perlu dipastikan sebelum skema v1.0 dikunci.

## Aturan pemeliharaan

- Jangan menghapus item terbuka hanya karena telah muncul dalam amendment proposal.
- Temuan audit bukan persetujuan strategi.
- Jika item disetujui, catat pemilik, teks keputusan, tanggal, alasan, bukti, dan rujukan ADR-002.
- Perbarui indeks ini hanya setelah register utama diperbarui.
