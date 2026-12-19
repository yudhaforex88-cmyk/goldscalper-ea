# Panduan Kontribusi

## Sumber kebenaran
- ADR-002 adalah satu-satunya sumber normatif arsitektur dan aturan strategi.
- Amandemen berstatus DRAFT/PROPOSED belum mengubah aturan.
- Perubahan strategi, formula, nilai risiko, parameter terkunci, atau arti skema CSV harus diamandemen dalam docs dan disetujui sebelum perubahan kode.

## Cabang
- main: cabang stabil/protected; hanya melalui pull request yang memenuhi acceptance gates.
- `build/<batch>-<scope>`: implementasi satu batch (contoh build/b0-foundation).
- `docs/<scope>`: perubahan dokumentasi/ADR tanpa implementasi (contoh docs/adr-audit-remediation).
- `fix/<scope>`: perbaikan non-strategi yang terisolasi.
- Satu branch dan satu issue per batch. Branch tidak langsung digabung ke main tanpa review dan bukti acceptance.

## Commit
Format: `<tipe>(<scope>): <ringkasan>`
Tipe: feat, fix, refactor, docs, test, chore.
Contoh:
- docs(goldscalper): revise ADR amendment after audit
- fix(csv-writer): handle initialization failure

## Aturan desain dan pengujian
1. Patuhi dependency contract yang sudah disetujui di ADR-002; manifest mesin hanya berlaku setelah diselaraskan.
2. Perubahan switch mode, risk, execution, hash identity atau CSV schema wajib mengubah dokumen normatif pada PR yang sama dan memiliki migration/test plan.
3. Parameter baru harus dinyatakan optimized atau locked di parameters.md dengan rujukan ADR-002.
4. EA tidak boleh mengubah parameter live atau mengoptimasi dirinya sendiri.
5. Setiap batch menambah skenario di tests/scenarios.md.
6. CI, lint, Python tests, MetaEditor compile dan MT5 runtime parity adalah bukti yang berbeda.
7. Jangan hapus ZIP/folder arsip sebelum inventaris, hash dan keputusan pemilik dicatat.

## Rilis
Tag vX.Y.Z; perbarui VERSION dan CHANGELOG.md melalui sumber versi tunggal. Simpan .set terpilih di presets dengan nama versi_param_hash.set setelah kandidat lolos protokol seleksi dan forward validation.
