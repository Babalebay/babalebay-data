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
