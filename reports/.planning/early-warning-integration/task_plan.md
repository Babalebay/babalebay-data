# Task Plan: Integrasi Early Warning (rule-based scorer) ke babalebay-web

## Goal

Fitur "Early Warning Risiko Keterlambatan" (rule-based, trailing on-time rate) terintegrasi ke `notifications.routes.js` di babalebay-web, dengan parity gate `fs_kpi_parity.py --data-source umkm_clean` sebagai prasyarat, dan keputusan 5 divergensi KPI terselesaikan bersama tim FS.

## Next Step

Serahkan `reports/fs_sync_agenda_draft.md` ke tim FS dan jadwalkan sesi keputusan untuk divergensi (i)–(iii).

## Current Phase

Phase 2 — Menunggu keputusan FS

## Phases

### Phase 1: Fondasi analisis & kontrak — **complete**

- [x] Studi alignment DS↔FS (`reports/web_repo_alignment_study.md`, terverifikasi silang 26 klaim)
- [x] Koreksi kontrak: `fs_kpi_parity.py --data-source`, `dashboard_contract.md` lengkap + Known divergences
- [x] Prototype early-warning (`notebooks/04_late_payment_risk.ipynb`): verdict rule-based
- [x] Spesifikasi fitur: `reports/early_warning_spec.md`
- [x] Draft agenda sinkronisasi: `reports/fs_sync_agenda_draft.md`

### Phase 2: Keputusan & baseline parity — **in_progress**

- [ ] Tim FS memutuskan divergensi (i) merged-payment KPI1, (ii) basis monthly_trend, (iii) definisi KPI3-4 unpaid
- [ ] Baseline parity live: `FS_BASE_URL=... FS_EMAIL=... FS_PASSWORD=... .venv/bin/python scripts/fs_kpi_parity.py --data-source umkm_clean` — semua baris harus OK atau selisihnya terdokumentasi
- [ ] Konfirmasi ambang rule (`ot_rate_6m < 0,55`, `streak >= 3`) dengan pemilik

### Phase 3: Implementasi web (milik tim FS) — pending

- [ ] Job scan H-3 + pembuatan notifikasi `EARLY_WARNING` + dedup per (room, periode_bulan)
- [ ] Unit test di repo web

### Phase 4: Verifikasi & rollout — pending

- [ ] Ulangi parity live pasca-integrasi
- [ ] Shadow mode: bandingkan flag early-warning vs outcome aktual 1–2 periode
- [ ] Pilot satu blok kamar → rollout penuh

## Decisions

- **Rule-based champion, bukan ML**: bootstrap CI95 [−5,1pp,+10,5pp] memuat 0 → tidak ada bukti logreg mengalahkan heuristik. Model ML hanya boleh jadi challenger di shadow mode, dan itu pun harus menang dulu di uji yang sama.
- **Cold-start = netral**: kamar tanpa ≥6 periode selesai tidak di-flag otomatis; keputusan manual oleh pengurus (lihat spec §3).
- **`data_source=umkm_clean` default di parity**: parity hanya apples-to-apples pada data impor DS.
- **Settled-only untuk fitur early-warning**: ikuti definisi DS; divergensi (iii) menunggu keputusan FS.
- **3D room-map tidak direplikasi**: data DS tidak punya koordinat denang; visualisasi final = plotly waffle+heatmap di nb02.

## Errors / Catatan

- `gap_bulan` sempat diduga leakage oleh audit — diverifikasi false positive (periode berjalan memang diketahui saat prediksi); encoding diperbaiki ke ordinal bulan sejati.
- Rename variabel di nb04 sempat merusak notebook (`yte` tersisa) — diperbaiki, eksekusi 0 error.
