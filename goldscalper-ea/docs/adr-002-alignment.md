# ADR-002 — Addendum Penyelarasan Repository

Status: Addendum dokumentasi | Tanggal: 2026-12-19  
Dokumen sumber: ADR-002, “Spesifikasi Alur Logika dan Panduan Pembangunan”, versi yang diberikan 2026-12-19.

> Addendum ini menyelaraskan dokumen repository dengan ADR-002 sumber. Ia bukan pengganti isi lengkap ADR-002. Jika ringkasan repository berbeda dari dokumen sumber ADR-002, dokumen sumber ADR-002 yang berlaku.

## 1. Kedudukan keputusan

ADR-002 melengkapi ADR-001 dan menjadi acuan rinci pembangunan. Alur dasar strategi tidak diubah: Market -> Signal -> Risk -> Trade. Klarifikasi pentingnya adalah pemisahan dua jalur order:
- Open dan fill melewati RiskGate dan harus membawa GateDecision approved dengan request_hash yang cocok.
- Close dan modify protektif dijalankan melalui OrderExecutor tanpa RiskGate. Guard hanya memblokir eksposur baru dan tidak boleh menghalangi exit/proteksi.

Pemilik keputusan, dependensi modul, urutan T0-T6, state machine, invariant, dan taksonomi alasan penolakan tetap mengikuti bagian terkait dalam ADR-002 sumber.

## 2. CSV sebagai workstream data terpisah

CSV adalah telemetry/dataset untuk penilaian, bukan mesin keputusan. EA dan indikator merekam parameter serta keadaan/keputusan yang diperlukan. Pipeline Python terpisah melakukan validasi, join, pelabelan split, evaluasi, walk-forward, dan menghasilkan kandidat .set.

Cakupan telemetry harus mencakup:
- provenance run, versi EA/indikator, parameter, serta hash;
- pivot/fraktal, struktur, zona, mode, skor dan komponen skor;
- sinyal diterima maupun ditolak beserta alasan;
- guard, risiko, basket, OP, pending/fill/cancel, dan eksekusi;
- outcome termasuk profit/loss, R, MAE/MFE, slippage, komisi, dan swap.

Jangan membatasi dataset pada transaksi yang benar-benar dibuka. Rekaman sinyal yang ditolak dibutuhkan untuk menilai filter dan ambang secara offline.

## 3. Dataset awal

Dataset awal dibangun melalui MT5 Strategy Tester dengan cakupan historis target 3-5 tahun. Rentang aktual ditentukan oleh ketersediaan dan kualitas data historis. Periode, model tick, sumber data, gap, spread, dan keterbatasan harus dicatat di run_manifest; data yang tidak tersedia tidak boleh direka.

MT5 menjalankan backtest dan menghasilkan CSV mentah. Python mengolah CSV tersebut; Python tidak menggantikan Strategy Tester dan tidak boleh mengarang ulang keputusan EA yang tidak terekam.

## 4. Siklus evaluasi dan optimasi

MT5 Strategy Tester -> EA + indikator -> CSV mentah -> Python ingest/validasi/join -> evaluasi -> walk-forward/seleksi -> kandidat .set -> validasi ulang di Strategy Tester -> forward test.

Kandidat .set bukan otomatis konfigurasi live-ready. Holdout dan protokol anti-overfitting tetap mengikuti ADR-002 sumber §8. Data dengan logic_hash atau constants_hash berbeda tidak digabung dalam satu seleksi.

## 5. Batch pembangunan

Urutan batch repository mengikuti ADR-002 sumber §9:
B0 Fondasi; B1 Akun dan waktu; B2 Pivot; B3 Zona dan mode; B4 Sinyal (SIGNAL_ONLY); B5 Filter dan risiko; B6 Eksekusi; B7 Pipeline Python; B8 Optimasi dan forward.

Penyelarasan dokumentasi ini tidak mengubah kode strategi atau parameter strategi. Implementasi dilakukan setelah dokumen dan kontrak sinkron.

## 6. Riwayat addendum

| Tanggal | Perubahan | Alasan |
|---|---|---|
| 2026-12-19 | Menyelaraskan ringkasan arsitektur, kontrak CSV, roadmap, state machine, parameter, dan open items dengan ADR-002; menegaskan dua jalur order serta pipeline CSV terpisah dan dataset awal 3-5 tahun. | Menghilangkan drift dokumentasi tanpa mengubah alur dasar strategi. |
