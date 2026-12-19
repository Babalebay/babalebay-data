# Progress: Integrasi Early Warning (rule-based scorer)

## 2026-12-17

- Commit `78bd6ed`: kontrak KPI + nb02/03/04 + alignment study + parity `--data-source`.
- `notebooks/02`: heatmap statis digantikan cell plotly interaktif (waffle bulan + toggle heatmap % tepat waktu/KPI3); header tl;dr; sensitivitas ambang kamar; eksekusi 0 error.
- `notebooks/04`: bootstrap signifikansi + sensitivitas threshold + kalibrasi logreg ditambahkan; verdict diperketat menjadi "tidak ada bukti ML > heuristik".
- `notebooks/03`: header + framing spot-check + caveat klaster permutation.
- `reports/early_warning_spec.md` dibuat (rule `ot_rate_6m<0,55 OR streak>=3`, integrasi notifications, parity gate).
- `reports/fs_sync_agenda_draft.md` dibuat (5 divergensi, bahasa Indonesia, siap diteruskan).
- `reports/figures_draft/` dihapus setelah prototipe plotly diadopsi ke nb02; preview server dimatikan.
- Status: **Phase 1 complete; Phase 2 menunggu tim FS** (agenda sinkronisasi + baseline parity live).
- Konfirmasi dengan PM: model ML hanya untuk checklist/demonstrasi side-quest, bukan kandidat deploy → selaras dengan framing champion–challenger.
- nb04: fitur `blok_*` (one-hot A/C/D, drop_first) ditambahkan sesuai daftar fitur PM; re-eksekusi 0 error, metrik berubah tipis (logreg AUC 0,742/AP 0,404; HGB 0,685/0,266; bootstrap CI95 [−5,0;+10,0]) — verdict tidak berubah; `blok_*` importance ≈ 0. Findings/spec/task_plan disinkronkan.

## 2026-12-18

- Web lokal dijalankan dari nol: docker `babalebay-mysql` (mysql:8.4, native-password ON), `backend/.env` dev, `db:init` + `db:seed` + `db:import-ds` (1.538 tagihan `umkm_clean`). Backend :5000 + frontend :5173 hidup; login owner OK.
- **Baseline parity live pertama**: `fs_kpi_parity.py --all-periods` → 100 kombinasi, 27 BEDA — semuanya `penerimaan_sewa` KPI 1, dan tiap selisih terverifikasi = total baris `is_merged_payment_date=1` bulan itu (≈Rp57,9jt total). Divergensi (i) terbukti kuantitatif. Detail di findings.md.
- Simulasi dialektis keputusan 5 divergensi disusun (lihat jawaban ke user; ringkas: join untuk (i), align basis payment-month untuk (ii), split metrik untuk (iii), fix import-ds untuk (iv), kanonik `A-01` untuk (v)).
- Peta integrasi early-warning disusun: ENUM `event_type` perlu ALTER + kolom `dedup_key`; rule-based = migrasi+service+route; ML menambah feature-parity/serving/versioning/monitoring.

## 2026-12-18 (lanjutan) — FS merespons: commit `bb4e9a6` di branch `feat/owner-remind-staff`

Review mandiri + verifikasi live di backend lokal (setelah `db:migrate`):

- **Poin 1 (merged-payment)**: KPI 1 mengecualikan `is_merged_payment_date=1` via JOIN invoices saat filter periode aktif — sesuai rekomendasi join, bukan propagasi flag.
- **Poin 2 (monthly_trend)**: `penerimaan_sewa` dialihkan ke basis payment-month (`SUM(payments.nominal_bayar)` APPROVED per `tgl_bayar`, merged dikecualikan); basis billing-month dipertahankan sebagai field baru `total_terbayar_periode`. Divergensi tidak di-rename tapi di-align + dipertahankan dua-duanya.
- **Poin 3 (KPI 3–4)**: settled-only untuk `persen_tepat_waktu`/`hari_keterlambatan_rata_rata`; live-overdue dipisah ke `tagihan_overdue_aktif` + `umur_tunggakan_avg` — persis resolusi split-metrik.
- **Poin 4 (import-ds.js)**: verifikasi KPI diganti ke `SUM(payments.nominal_bayar)` APPROVED; DELETE rooms/tenants scoped `data_source='umkm_clean'` dengan guard NOT EXISTS; `due_date_status` mapping diperbaiki (ENUM diperluas `perlu_verifikasi`/`tidak_berlaku`, unknown → `perlu_verifikasi`, priority merge conservative).
- **Poin 5 (kamar/kontrak)**: respons `kamar` dinormalisasi kanonik `A-01` (verified: `?kamar=A1` → `"A-01"`); `docs/API_CONTRACT_BE.md` mendokumentasikan kedua basis + split metrik + kanonik kamar.
- Tambahan: endpoint `POST /tasks/remind-staff`, test #9 parity di `security-and-api.test.js`, default skenario laporan → `dengan_asumsi`, FE TrendChart/TrendPage menampilkan kedua basis dengan label eksplisit.

**Verifikasi parity pasca-fix**: `fs_kpi_parity.py --all-periods` → **100 kombinasi, 0 field berbeda** (sebelumnya 27 BEDA). Verified live: Nov 2025 `penerimaan_sewa`=67,3jt (kini = Streamlit), `total_terbayar_periode`=67,8jt.

**Status**: kelima divergensi resolved di branch `feat/owner-remind-staff` — belum merge ke `main`; menunggu review/merge tim FS. Gate berikutnya: integrasi early-warning (butuh ALTER ENUM `event_type` + `dedup_key`).

## 2026-12-19 — Paket implementasi rule-based diserahkan

- `scripts/early_warning_flags.py` dibuat: scorer referensi champion (Python) dari `payments_clean.csv`; aturan `ot_rate_6m<0,55 (n>=6) OR streak>=3`, cold-start netral.
- **Cross-validasi ganda**: query SQL kanonik diuji di DB web (periode 2025-12) → 3 flag (A-12, D-13, D-03); output Python identik. D-01 sempat false-positive di query ad-hoc (tidak punya tagihan 2025-12) — desain kandidat sudah mengecualikannya.
- `reports/early_warning_fs_handoff.md` ditulis: migrasi ENUM+dedup_key, service+endpoint `POST /early-warning/scan` (dry_run), dedup, testing, rollout shadow→aktif, acceptance criteria.
- Status: **menunggu tim FS implementasi**; parity gate 0 BEDA tetap prasyarat.
