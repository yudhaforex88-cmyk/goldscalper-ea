# WP-09 Repository Hygiene Inventory

**Tanggal inventaris:** 2026-12-21  
**Branch yang diperiksa:** `build/b0-foundation`  
**Commit dasar yang diperiksa:** `4f8d719eecbdf1c1b4a8e34fed36a33bb5f498b646ee6142a8dc25df10845449`  
**Ruang lingkup:** inventaris arsip ZIP, struktur repository aktif, nested Git metadata, serta CI/evidence layout.  
**Status:** INVENTORY COMPLETE — DEC-09 APPROVED 2026-12-21; retain archive as a temporary historical snapshot.

## 1. Ringkasan temuan

- Root repository memiliki tiga komponen utama: `.github/workflows/ci.yml`, `docs/HANDOFF-CHECKPOINT-2026-12-20.md`, dan project aktif di `goldscalper-ea/`; arsip `goldscalper-ea.zip` juga tracked di root.
- Workflow CI berada di luar folder project dan menetapkan `working-directory: goldscalper-ea`. Ini adalah layout wrapper-repository yang memang dipakai CI saat ini.
- Recursive Git tree pada commit dasar tidak memiliki path `goldscalper-ea/goldscalper-ea/`, tidak memiliki gitlink/submodule untuk project tersebut, dan tidak mencatat direktori `.git` di dalam folder project aktif.
- Arsip ZIP adalah snapshot lebih lama bertanggal 2026-12-18, berisi embedded `.git` directory dari repository lain/checkout sebelumnya, dan bukan salinan sinkron dari HEAD.
- Tidak ada file yang dipindahkan, dihapus, diekstrak ke working tree, atau diubah sebagai bagian inventaris ini.

## 2. Identitas arsip

| Atribut | Hasil |
|---|---|
| Path tracked | `goldscalper-ea.zip` |
| Ukuran arsip | 119,154 bytes |
| SHA-256 | `9a4e9062b65a3b00f061c0f18f3a2324635b8d41e187d871be388b10c6243896` |
| Total ZIP entries | 283 |
| Directory entries | 116 |
| File entries | 167 |
| File di dalam embedded `.git/` | 111 |
| File project di luar embedded `.git/` | 56 |
| Total ukuran uncompressed file project | 32,353 bytes |
| Tanggal ZIP entries | 2026-12-18 |
| Versi di dalam arsip | `0.1.0-skeleton` |

Embedded Git metadata:
- `.git/HEAD` menunjuk ke `refs/heads/main`.
- Ref `main` dan `develop` keduanya menunjuk ke `f076bd8ff25b3bb483ec3c513bb85e1b8bdddfa1`.
- Ref di atas adalah metadata dari repository yang dikemas dalam ZIP; jangan memperlakukannya sebagai HEAD branch remote saat ini.

ZIP entries menggunakan prefix `goldscalper-ea/`. Karena itu, ekstraksi harus mempertimbangkan working directory: ekstraksi di root repository dapat menimpa isi project aktif, sedangkan ekstraksi dari dalam project dapat membuat jalur duplikat `goldscalper-ea/goldscalper-ea/`.

## 3. Perbandingan isi ZIP dengan project pada HEAD

Perbandingan dilakukan pada commit dasar yang tercantum di atas. Path ZIP dinormalisasi dengan menghapus prefix `goldscalper-ea/`; file di dalam embedded `.git/` tidak dihitung sebagai file project.

| Kategori | Jumlah |
|---|---:|
| File project di ZIP | 56 |
| File project tracked pada HEAD | 87 |
| Path yang ada pada keduanya | 51 |
| Path sama dengan CRC-32 sama | 32 |
| Path sama tetapi CRC-32 berbeda | 19 |
| Hanya ada di ZIP | 5 |
| Hanya ada pada HEAD | 36 |

CRC-32 dipakai sebagai pembanding checksum konten untuk triage file-level. CRC-32 bukan hash kriptografis; sebelum keputusan penghapusan atau pemulihan file individual, konten yang relevan perlu diverifikasi ulang dengan hash kriptografis setelah diekstrak ke lokasi sementara yang aman.

### 3.1 Path bersama dengan CRC-32 sama (32)

```text
data/news/README.md
data/news/news_high.sample.csv
presets/README.md
scripts/link_to_mt5.ps1
scripts/link_to_mt5.sh
src/MQL5/Include/GoldScalper/Account/AccountProfile.mqh
src/MQL5/Include/GoldScalper/Filters/NewsFilter.mqh
src/MQL5/Include/GoldScalper/Filters/SessionFilter.mqh
src/MQL5/Include/GoldScalper/Filters/SpreadFilter.mqh
src/MQL5/Include/GoldScalper/Logging/EventLogger.mqh
src/MQL5/Include/GoldScalper/Market/PivotReader.mqh
src/MQL5/Include/GoldScalper/Market/StructureM5.mqh
src/MQL5/Include/GoldScalper/Market/ZoneEngine.mqh
src/MQL5/Include/GoldScalper/Risk/EquityGuard.mqh
src/MQL5/Include/GoldScalper/Risk/LotCalculator.mqh
src/MQL5/Include/GoldScalper/Risk/RiskGate.mqh
src/MQL5/Include/GoldScalper/Signal/ModeSwitch.mqh
src/MQL5/Include/GoldScalper/Signal/PatternM5.mqh
src/MQL5/Include/GoldScalper/Signal/ScoreM30.mqh
src/MQL5/Include/GoldScalper/Signal/SignalBuilder.mqh
src/MQL5/Include/GoldScalper/Trade/BasketManager.mqh
src/MQL5/Include/GoldScalper/Trade/ExitManager.mqh
src/MQL5/Include/GoldScalper/Trade/OrderExecutor.mqh
src/MQL5/Indicators/GoldScalper/PivotFractal.mq5
tests/README.md
tests/python/test_placeholder.py
tests/scenarios.md
tests/tester/README.md
tools/ingest.py
tools/make_set.py
tools/requirements.txt
tools/walkforward.py
```

### 3.2 Path bersama tetapi CRC-32 berbeda (19)

```text
.gitignore
CHANGELOG.md
CONTRIBUTING.md
README.md
VERSION
docs/architecture.md
docs/csv-schema.md
docs/open-items.md
docs/parameters.md
docs/roadmap.md
docs/state-machine.md
src/MQL5/Experts/GoldScalper/GoldScalper.mq5
src/MQL5/Include/GoldScalper/Config/Constants.mqh
src/MQL5/Include/GoldScalper/Config/Inputs.mqh
src/MQL5/Include/GoldScalper/Core/Clock.mqh
src/MQL5/Include/GoldScalper/Core/Types.mqh
src/MQL5/Include/GoldScalper/Core/Utils.mqh
src/MQL5/Include/GoldScalper/Logging/CsvWriter.mqh
tools/README.md
```

Perbedaan ini menegaskan bahwa ZIP tidak boleh dipakai untuk menimpa folder project pada HEAD.

### 3.3 Hanya ada di ZIP (5)

```text
.editorconfig
.gitattributes
.github/ISSUE_TEMPLATE/module-task.md
.github/pull_request_template.md
presets/.gitkeep
```

Kelima file ini merupakan kandidat untuk ditinjau secara selektif; keberadaannya di ZIP belum otomatis berarti harus dipulihkan.

### 3.4 Hanya ada pada HEAD (36)

```text
docs/ADR-CODING-REMEDIATION-B0.md
docs/adr-002-alignment.md
docs/adr-002-alur-logika.md
docs/amendments/ADR-002-A01-decision-ownership.md
docs/amendments/ADR-002-A02-zone-state-machine.md
docs/amendments/ADR-002-A03-basket-execution.md
docs/amendments/ADR-002-A04-risk-guard.md
docs/amendments/ADR-002-A05-hash-identity.md
docs/amendments/ADR-002-A06-csv-schema.md
docs/audit/independent-audit-handoff.md
docs/audit/independent-audit-report-2026-12-19.md
docs/audit/remediation-register-2026-12-20.md
docs/coding/ADR-CODING-B0.md
docs/coding/dependency-manifest.json
docs/coding/implementation-roadmap.md
docs/decisions/strategy-decision-register.md
docs/evaluation/csv-evaluation-protocol.md
docs/evaluation/dataset-manifest-spec.md
docs/evaluation/trial-ledger-spec.md
docs/governance/adr-governance-and-repository-hygiene.md
docs/governance/project-roles-and-workflow.md
docs/param-hash.md
docs/parameter-inventory.md
docs/parameters.md
docs/roadmap.md
docs/state-machine.md
docs/superpowers/plans/2026-12-19-goldscalper-adr-coding-plan.md
docs/superpowers/specs/2026-12-19-goldscalper-adr-design.md
scripts/compile_mql5.ps1
scripts/lint_includes.py
src/MQL5/Scripts/GoldScalper/Tests/ParamHashParity.mq5
tests/fixtures/param_hash/case_01.set
tests/fixtures/param_hash/case_02.set
tests/fixtures/param_hash/case_03.set
tests/fixtures/param_hash/case_04.set
tests/fixtures/param_hash/case_05.set
tests/python/test_param_hash.py
tests/python/test_version_contract.py
tools/param_hash.py
```

## 4. Struktur repository dan CI

Verified pada commit dasar:
- `.github/workflows/ci.yml` berada pada root repository.
- Workflow menggunakan `working-directory: goldscalper-ea`.
- Project source, tests, tools, dan dokumentasi project berada di `goldscalper-ea/`.
- `goldscalper-ea/.gitignore` berada pada project root dan memuat pengecualian untuk fixture resmi `tests/fixtures/param_hash/*.set`.
- Tidak ditemukan `goldscalper-ea/goldscalper-ea/` pada recursive tree commit dasar.
- Tidak ditemukan tracked nested `.git/` atau gitlink/submodule pada project aktif.
- Tidak ditemukan repository-root `.gitignore` pada tree commit dasar; ignore rules saat ini berada pada project root.

Kesimpulan: struktur aktif saat ini berfungsi sebagai outer repository dengan project root satu tingkat di bawahnya. CI sudah menyesuaikan layout tersebut. Tidak ada dasar dari hasil inventaris ini untuk melakukan pemindahan folder.

## 5. Evidence directory dan bukti validasi

CI evidence tersedia untuk commit dasar:
- Push run #143: https://github.com/yudhaforex88-cmyk/goldscalper-ea/actions/runs/50712263685 — completed/success.
- Pull request run #144: https://github.com/yudhaforex88-cmyk/goldscalper-ea/actions/runs/50712270624 — completed/success.
- Keduanya berjalan pada `build/b0-foundation` dan SHA `4f8d719eecbdf1c1b4a8e34fed36a33bb5f498b646ee6142a8dc25df10845449`.
- Log CI #143: include lint melintasi 27 file source MQL5; pytest `19 passed`.

Evidence terpisah dicatat di `docs/audit/evidence/WP-09-EVIDENCE-2026-12-21.md`. Addendum compile ulang 2026-12-21 pukul 11:52 WITA sudah terikat ke source commit `4f8d719eecbdf1c1b4a8e34fed36a33bb5f498b646ee6142a8dc25df10845449` melalui SHA checkout lokal, working tree bersih, serta normalisasi dan perbandingan teks 27 file source MQL5. Build number MetaEditor/terminal tetap belum direkam. G3 tetap PARTIAL karena harness parity masih memakai legacy `CONST_V1`.

## 6. Disposition dan keputusan Owner

Belum ada tindakan archive:
- `goldscalper-ea.zip` tetap tracked dan tidak dihapus atau dipindahkan.
- Tidak ada konten ZIP yang diekstrak atau disalin kembali.
- Tidak ada struktur folder aktif yang diubah.

**DEC-09 — APPROVED 2026-12-21.** Project Owner menyetujui `goldscalper-ea.zip` dipertahankan sebagai snapshot historis sementara.

Batas keputusan:
- ZIP tetap tracked pada path root `goldscalper-ea.zip` dan tidak diubah.
- ZIP tidak diekstrak ke folder aktif.
- Tidak ada file dari arsip yang dipulihkan, disalin, atau digunakan untuk overwrite.
- Tidak ada pemindahan, penghapusan, atau restrukturisasi repository yang diotorisasi.
- Perubahan custody/lokasi arsip atau perubahan layout memerlukan keputusan Owner terpisah.

Keputusan ini mencatat preservasi, bukan otorisasi cleanup. Lima file unik dan embedded Git history tetap berada di dalam snapshot historis.

## 7. Status WP-09

| Kriteria | Status |
|---|---|
| ZIP filename, size, SHA-256, entries, contents | COMPLETE |
| ZIP overlap/unique inventory vs HEAD | COMPLETE |
| Nested project and root CI reconciliation | COMPLETE |
| Evidence references and commit identity | COMPLETE for CI; MetaEditor checkout SHA still unbound |
| Owner disposition (DEC-09) | APPROVED 2026-12-21 — retain ZIP as temporary historical snapshot |
| Archive move/delete/restructure | NOT AUTHORIZED; no repository mutation |
| CI evidence and exact commit reference | AVAILABLE — commit-bound CI runs #143/#144 on `4f8d719e...` |
| Owner-supplied MetaEditor evidence | Preserved; local checkout SHA still unbound |

**WP-09 inventory and Owner-disposition work are COMPLETE.** The archive remains untouched. The separate MetaEditor evidence-to-checkout binding remains an evidence follow-up; it does not authorize archive or layout changes.
