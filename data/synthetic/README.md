# Contoh pembayaran sintetis

`pembayaran_sintetis.csv` berisi tujuh tagihan fiktif untuk pengujian. ID kamar, tanggal, dan nominal dibuat khusus untuk contoh. Satu baris mewakili satu tagihan dengan maksimal satu pembayaran. Nominal memakai rupiah bulat.

Pakai **20 Agustus 2025** sebagai tanggal acuan. Untuk tagihan yang dipastikan belum dibayar dalam contoh ini, nominal pembayaran bernilai `0` dan tanggal pembayaran kosong. Lihat [kamus data](../../reports/data_dictionary.md) untuk aturan ketika informasi pembayaran di pembukuan asli belum jelas.

| ID tagihan | Hasil yang diharapkan | Sisa tagihan (Rp) |
| --- | --- | ---: |
| `SYN-T001` | Lunas sebelum jatuh tempo | 0 |
| `SYN-T002` | Lunas pada tanggal jatuh tempo | 0 |
| `SYN-T003` | Lunas 4 hari setelah jatuh tempo | 0 |
| `SYN-T004` | Parsial, sisa belum jatuh tempo | 350.000 |
| `SYN-T005` | Parsial, sisa sudah lewat jatuh tempo | 500.000 |
| `SYN-T006` | Belum bayar, belum jatuh tempo | 700.000 |
| `SYN-T007` | Belum bayar, sudah lewat jatuh tempo | 800.000 |

Kalau semua baris dipakai, total tagihan Rp5.100.000, total dibayar Rp2.750.000, dan total sisa Rp2.350.000.
