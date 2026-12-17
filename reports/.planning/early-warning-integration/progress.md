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
