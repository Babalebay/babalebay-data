# Findings: Integrasi Early Warning (rule-based scorer)

## Bukti kunci (semua terverifikasi)

### Mutu model (notebook 04, test 2025, n=520 tagihan, 61 flag)

| Model | AUC | AP | Precision@k | Recall@k |
|---|---|---|---|---|
| Baseline ot_rate_6m<0,55 | — | — | 44,3% | 37,0% |
| LogisticRegression | 0,742 | 0,404 | 45,9% | 38,4% |
| HistGradientBoosting | 0,685 | 0,266 | 27,9% | 23,3% |

- Fitur model kini sesuai daftar PM: riwayat telat (`lag_prev`, `streak_prev`, `max_streak_12m`), rasio telat (`ot_rate_3m/6m/12m`), blok (`blok_C`, `blok_D` one-hot, A referensi), nominal (`nominal_tagihan`), jatuh tempo (`bulan`/`hari_jatuh_tempo`). `blok_*` permutation importance ≈ 0 — blok bukan driver setelah histori telat dihitung.
- Paired bootstrap (2000×): diff precision = +2,3pp, **CI95 [−5,0; +10,0]**, P(diff≤0)=0,363 → tidak signifikan.
- Sensitivitas threshold baseline: thr 0,45–0,50 → precision 55,8%; thr ≥0,55 → 44,3%. **Pemilihan ambang lebih berpengaruh daripada model.**
- Feature importance: `avg_lag_3m`, `lag_prev` (momentum telat).
- Kalibrasi logreg: desil atas prediksi 61,1% vs aktual 51,9% — overconfident moderat; HGB lebih buruk dari baseline di test 2025 (AP 0,266).

### Stabilitas temuan lintas notebook (PCS)

- Daftar "5 kamar masalah" (on-time<55%, n≥20): **D8 & D14 stabil di semua 9 kombinasi** ambang (n∈{15,20,25} × on-time∈{50,55,60}%); D9 borderline (hilang di n_min=25); A14 masuk di thr 60%.
- U-shaped on-time 2023→2025 dan ICC≈0,13 (klaster per kamar) stabil; permutation test bersifat anti-konservatif karena klaster — diperlakukan eksploratif.
- Validasi KPI: 20/20 invoice cocok pada 4 field + 0 discrepancy agregasi (spot check, bukan powered validation).

### Divergensi kontrak (lihat dashboard_contract.md §Known divergences)

1. 39 merged-payment rows: DS keluarkan dari rekap bulanan; web masukkan ke KPI1 via fallback `tgl_bayar` (`payments.tgl_bayar NOT NULL`).
2. `monthly_trend` web = `SUM(total_terbayar)` per `periode_bulan`; DS = `SUM(nominal_alokasi_sewa)` per `tanggal_pembayaran`.
3. KPI3-4 web hitung BELUM_BAYAR/SEBAGIAN sebagai eligible + overdue vs hari ini; DS settled-only. Identik untuk umkm_clean (semua LUNAS).
4. `import-ds.js`: verifikasi `SUM(total_terbayar)`; DELETE re-import hanya payments+invoices; mapping `status_jatuh_tempo` non-asumsi → 'excel'.
5. Format kamar `A1` (DS) ↔ `A-01` (web); `kamar` di respons KPI echo input mentah.

### Baseline parity live — 2026-12-18 (web lokal + data umkm_clean asli)

Environment: `babalebay-web` @ `c4f268f`, backend lokal :5000, MySQL docker `babalebay-mysql`, data `umkm_clean` (1.538 tagihan) + seed synthetic. Perintah:

```bash
FS_BASE_URL=http://localhost:5000/api/v1 FS_EMAIL=owner@babalebay.id FS_PASSWORD=owner123 \
  .venv/bin/python scripts/fs_kpi_parity.py --all-periods
```

Hasil: **100 kombinasi filter, 27 field berbeda — semuanya `penerimaan_sewa` (KPI 1), FS selalu lebih tinggi, hanya pada `dengan_asumsi`/`tanpa_asumsi` di bulan 2024-02 s.d. 2025-06.** Agregat ALL cocok 100%.

**Verifikasi kuantitatif**: setiap selisih = persis `SUM(payments.nominal_bayar)` baris `is_merged_payment_date=1` per bulan `tgl_bayar` (query langsung ke DB web). Contoh:

| Periode | DS (lokal) | FS | Selisih | = merged rows |
|---|---|---|---|---|
| 2024-12 | 45.950.000 | 56.150.000 | 10.200.000 | 7 rows / Rp10.200.000 |
| 2025-02 | 59.100.000 | 64.800.000 | 5.700.000 | 4 rows / Rp5.700.000 |
| 2025-04 | 45.900.000 | 51.300.000 | 5.400.000 | 4 rows / Rp5.400.000 |

Total 39 baris merged ≈ **Rp57,9jt** bocor ke KPI 1 bulanan web — divergensi (i) kini terbukti numerik, bukan asumsi. Selisih tanpa_asumsi/dengan_asumsi di bulan yang sama identik karena merged rows bukan asumsi.

**Implikasi untuk gate**: baseline direkam; target pasca-fix divergensi (i) = 0 BEDA pada run yang sama. Gate ke-3 (pasca-integrasi EARLY_WARNING) menambah verifikasi notifikasi.

### Gap yang ditemukan saat reframe (2026-12-17)

- **Cold-start**: kamar/hunian baru (<6 periode selesai) tidak punya `on_time_rate_6m` → di spec diputuskan netral (tidak flag), keputusan manual oleh pengurus. Ini gap nyata di spec v1 awal.
- Framing terminologi: artefak = **rule-based scorer (champion)**, bukan "ML system"; model ML hanya challenger di shadow mode. Nama plan dir: `.planning/early-warning-integration/`.

## Environment & reproduksi

- Repo: `~/projects/babalebay-data`, venv `.venv` (Python 3.10, sklearn 1.7.2, plotly 6.3.1).
- Jalankan ulang analisis: `.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/02_eda_payments.ipynb` (dan 03, 04).
- Parity live: butuh web server lokal + `FS_EMAIL`/`FS_PASSWORD` + `FS_BASE_URL=http://localhost:3000/api/v1`.
- Web repo (read-only referensi): `~/projects/babalebay-web` @ `c4f268f`.
