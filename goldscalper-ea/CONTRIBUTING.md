# Panduan Kontribusi

## Cabang
- `main`: stabil, hanya dari merge `develop` yang sudah lolos uji tester.
- `develop`: integrasi harian.
- `feature/<modul>`: satu cabang per modul (contoh `feature/zone-engine`).

## Commit
Format: `<tipe>(<modul>): <ringkasan>`
Tipe: `feat`, `fix`, `refactor`, `docs`, `test`, `chore`.
Contoh: `feat(zone-engine): status UTUH ke TERTEMBUS pada close H1`

## Aturan desain
1. Patuhi arah dependensi di README.
2. Perubahan aturan switch mode, risiko, atau skema CSV wajib mengubah `docs/` di PR yang sama
   dan menaikkan `schema_version` jika kolom CSV berubah.
3. Parameter baru: tentukan **dioptimasi** atau **terkunci** di `docs/parameters.md`.
4. EA tidak boleh mengubah parameternya sendiri di live.
5. Setiap modul punya skenario uji di `tests/scenarios.md`.

## Rilis
Tag `vX.Y.Z`, perbarui `VERSION` dan `CHANGELOG.md`. Simpan file `.set` terpilih di `presets/`
dengan nama `<versi>_<param_hash>.set`.
