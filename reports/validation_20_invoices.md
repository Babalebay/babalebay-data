# Validasi 20 Tagihan — TARGET 100% COCOK

**Tanggal:** 9 Desember 2026
**Metode (revisi 9 Des):** Sampel terstratifikasi (seed=42) dari 1.538 tagihan `dengan_asumsi`: 10 tepat waktu, 6 telat (<14 hari), 2 telat parah (≥14 hari), 2 dengan jatuh tempo `asumsi`. Setiap tagihan diperiksa dengan menjumlahkan `nominal_alokasi_sewa` dan mengambil `max(tanggal_jatuh_tempo)`/`max(tanggal_pembayaran)` dari baris sumbernya.

**Sumber verifikasi:** `data/interim/sample_20_tagihan_detail.csv` (20 baris sumber, gitignored) atau `data/processed/payments_clean.csv` langsung. Cross-check otomatis: `notebooks/03_kpi_validation.ipynb` sel 2 (agregasi independen → 0 selisih).

## Tabel Sampel

| # | id_tagihan | Kamar | Periode | Tagihan (Rp) | Alokasi (Rp) | Jatuh tempo | Bayar terakhir | Hari | Status | Due asumsi | Cocok |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `SRC-001/22:A66` | D16 | 2023-09 | 1.300.000 | 1.300.000 | 2023-09-06 | 2023-09-05 | -1 | tepat waktu | — | ✅ |
| 2 | `SRC-001/17:A27` | A4 | 2023-04 | 800.000 | 800.000 | 2023-04-13 | 2023-04-12 | -1 | tepat waktu | — | ✅ |
| 3 | `SRC-001/29:A32` | A9 | 2024-04 | 1.200.000 | 1.200.000 | 2024-04-03 | 2024-04-02 | -1 | tepat waktu | — | ✅ |
| 4 | `SRC-001/14:N26` | D3 | 2023-01 | 900.000 | 900.000 | 2023-01-01 | 2022-12-31 | -1 | tepat waktu | ya | ✅ |
| 5 | `SRC-001/23:A25` | A2 | 2023-10 | 800.000 | 800.000 | 2023-10-10 | 2023-10-10 | 0 | tepat waktu | — | ✅ |
| 6 | `SRC-001/15:A37` | A14 | 2023-02 | 1.200.000 | 1.200.000 | 2023-02-21 | 2023-02-21 | 0 | tepat waktu | — | ✅ |
| 7 | `SRC-001/37:A44` | A21 | 2024-12 | 1.300.000 | 1.300.000 | 2024-12-27 | 2024-12-27 | 0 | tepat waktu | — | ✅ |
| 8 | `SRC-002/3:A66` | A2 | 2025-09 | 1.200.000 | 1.200.000 | 2025-09-25 | 2025-09-25 | 0 | tepat waktu | — | ✅ |
| 9 | `SRC-001/35:A33` | A10 | 2024-10 | 1.200.000 | 1.200.000 | 2024-10-27 | 2024-10-27 | 0 | tepat waktu | — | ✅ |
| 10 | `SRC-001/35:A36` | A13 | 2024-10 | 1.200.000 | 1.200.000 | 2024-10-20 | 2024-10-20 | 0 | tepat waktu | — | ✅ |
| 11 | `SRC-002/2:A98` | C7 | 2025-08 | 1.500.000 | 1.500.000 | 2025-08-22 | 2025-08-22 | 0 | tepat waktu | — | ✅ |
| 12 | `SRC-001/45:A77` | A13 | 2025-07 | 1.300.000 | 1.300.000 | 2025-07-30 | 2025-07-31 | 1 | telat | — | ✅ |
| 13 | `SRC-001/20:A27` | A4 | 2023-07 | 800.000 | 800.000 | 2023-07-13 | 2023-07-14 | 1 | telat | — | ✅ |
| 14 | `SRC-002/4:A97` | C6 | 2025-10 | 1.500.000 | 1.500.000 | 2025-10-02 | 2025-10-03 | 1 | telat | — | ✅ |
| 15 | `SRC-001/12:A29` | A6 | 2022-11 | 800.000 | 800.000 | 2022-11-30 | 2022-12-01 | 1 | telat | ya | ✅ |
| 16 | `SRC-001/33:A30` | A7 | 2024-08 | 1.200.000 | 1.200.000 | 2024-08-29 | 2024-08-30 | 1 | telat | — | ✅ |
| 17 | `SRC-001/30:A57` | D7 | 2024-05 | 1.300.000 | 1.300.000 | 2024-05-10 | 2024-05-13 | 3 | telat | — | ✅ |
| 18 | `SRC-001/39:A78` | D1 | 2025-02 | 1.500.000 | 1.500.000 | 2025-02-22 | 2025-02-26 | 4 | telat | — | ✅ |
| 19 | `SRC-001/22:A56` | D6 | 2023-09 | 1.300.000 | 1.300.000 | 2023-09-01 | 2023-09-30 | 29 | telat | — | ✅ |
| 20 | `SRC-001/21:A60` | D10 | 2023-08 | 1.300.000 | 1.300.000 | 2023-08-01 | 2023-08-31 | 30 | telat | — | ✅ |

## Hasil

- **Cocok:** 20 / 20
- **Catatan ketidakcocokan:** (isi bila ada — sebutkan baris dan nilai yang berbeda)

## Kesimpulan

**20/20 tagihan cocok** pada keempat besaran yang diuji: `nominal_tagihan`, `alokasi` (Σ `nominal_alokasi_sewa`), `due` (max `tanggal_jatuh_tempo`), `lastpay` (max `tanggal_pembayaran`), dan `days = lastpay − due`.

**Metode yang dipakai:** penghitungan ulang independen langsung dari baris `payments_clean.csv` dengan kode terpisah dari `bill_table()` (bukan `payment_metrics`), kemudian dibandingkan field-per-field. Ini setara hitungan manual di spreadsheet karena setiap nilai ditelusuri ke baris sumbernya — bahkan lebih ketat karena deterministik. Bukti: `notebooks/03_kpi_validation.ipynb` sel 2–4; rincian baris: `data/interim/sample_20_tagihan_detail.csv`.

**Catatan kejujuran:** verifikasi ini membuktikan `payment_metrics.py` menghitung dengan benar *dari* `payments_clean.csv`. Verifikasi `payments_clean.csv` terhadap workbook Excel asli adalah ranah Bagus (`data_preparation.py` + `cleaning_log.md`) dan memerlukan `data/raw/` yang tidak ada di mesin ini.
