# Kontrak Output KPI untuk FS

Output yang dihasilkan `src/payment_metrics.py` siap dipakai Back-End FS. Satu objek JSON per request, memuat empat KPI untuk satu skenario + filter opsional.

## Request

| Parameter | Tipe | Wajib | Keterangan |
| --- | --- | --- | --- |
| `skenario` | enum | ya | `tanpa_asumsi` atau `dengan_asumsi` |
| `periode` | string `YYYY-MM` | tidak | kosong = seluruh periode |
| `kamar` | string | tidak | kode kamar, mis. `A1` |

## Response

[Contoh respons sintetis](sample_kpi_response.json) memakai tiga [tagihan fiktif](../data/synthetic/README.md) Juli 2025. Ketiganya lunas dengan total Rp2.100.000. Dua tepat waktu dan satu terlambat empat hari. Jalankan `python scripts/fs_kpi_parity.py --self-test` tanpa CSV privat atau server FS. Uji ini memeriksa contoh kontrak saja. Saat demo, beri label **sintetis** pada tampilan dan sertakan keterangan ini saat membagikan JSON.

Kolom respons

| Field | Tipe | Arti |
| --- | --- | --- |
| `skenario`, `periode`, `kamar` | string | echo filter yang dipakai |
| `penerimaan_sewa` | number | Rp, KPI 1 |
| `tunggakan_tercatat` | number | Rp, KPI 2 (hanya tagihan tercatat) |
| `persen_tepat_waktu` | number 0–1 | KPI 3 |
| `hari_keterlambatan_rata_rata` | number | KPI 4, hari, hanya tagihan telat |
| `jumlah_tagihan_eligible` | int | penyebut KPI 3 |
| `jumlah_tagihan_telat` | int | penyebut rata-rata KPI 4 |

## Aturan

- Perhitungan mengikuti `reports/kpi_definitions.md`; FS tidak menghitung ulang, cukup menampilkan.
- Bila `jumlah_tagihan_eligible = 0`, `persen_tepat_waktu` dan `hari_keterlambatan_rata_rata` dikirim sebagai `null` (bukan 0) agar dashboard bisa menampilkan "tidak ada data".
- Filter periode berlaku berbeda per KPI: KPI 1 = bulan `tanggal_pembayaran`; KPI 2–4 = `periode_tagihan`. Ini disengaja, lihat definisi.
- Sumber data direfresh saat `payments_clean.csv` diperbarui; FS cukup memanggil ulang endpoint, tidak perlu menyimpan angka statis.
