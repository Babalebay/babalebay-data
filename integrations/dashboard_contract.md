# Kontrak Output KPI untuk FS

Output yang dihasilkan `src/payment_metrics.py` siap dipakai Back-End FS. Satu objek JSON per request, memuat empat KPI untuk satu skenario + filter opsional.

## Autentikasi

Semua endpoint `/api/v1/dashboard/*` dilindungi JWT Bearer token.
Middleware `authenticate` → `authorize('owner')` dipasang di router level
(`babalebay-web/backend/src/middlewares/auth.js`, `babalebay-web/backend/src/routes/dashboard.routes.js` baris 8).

`scripts/fs_kpi_parity.py` mendapatkan token melalui login otomatis:
- POST `/api/v1/auth/login` dengan `FS_EMAIL` / `FS_PASSWORD` (env atau `--email` / `--password`),
  lalu memakai token yang dikembalikan sebagai `Authorization: Bearer <token>`.
- Tidak ada `FS_TOKEN` statis; token selalu di-refresh tiap run.

## Request — GET /api/v1/dashboard/kpi

Semua parameter query string bersifat opsional kecuali dinyatakan.
Sumber kebenaran: `resolveFilters()` dalam `dashboard.routes.js` baris ±198–208.

| Parameter | Tipe / Format | Keterangan |
| --- | --- | --- |
| `skenario` | enum: `tanpa_asumsi` \| `dengan_asumsi` | Default `tanpa_asumsi`. `dengan_asumsi` menyertakan baris `allocation_status = 'asumsi'`. |
| `periode` | string `YYYY-MM` | Filter bulan tunggal. KPI 1 memfilter `payments.tgl_bayar`; KPI 2–4 memfilter `invoices.periode_bulan`. Kosong = seluruh periode. |
| `from` | string `YYYY-MM` | Batas bawah rentang periode (inklusif). Diabaikan bila `periode` diisi. |
| `to` | string `YYYY-MM` | Batas atas rentang periode (inklusif). Diabaikan bila `periode` diisi. |
| `kamar` | string | Kode kamar, mis. `A1` atau `A-01` (lihat bagian *Konvensi kode kamar* di bawah). |
| `data_source` | string | Filter sumber data. `umkm_clean` = hanya data import DS. `umkm` = semua kecuali `synthetic`. `all` atau kosong = semua data. |
| `status_tagihan` | string | Filter status tagihan, mis. `LUNAS`, `BELUM_BAYAR`, `SEBAGIAN`. |

`scripts/fs_kpi_parity.py` mengirim `data_source` default `umkm_clean` agar perbandingan ketat antara DS CSV dan FS terjaga (arg `--data-source`).

## Response

[Contoh respons sintetis](sample_kpi_response.json) memakai tiga [tagihan fiktif](../data/synthetic/README.md) Juli 2025. Ketiganya lunas dengan total Rp2.100.000. Dua tepat waktu dan satu terlambat empat hari. Jalankan `python scripts/fs_kpi_parity.py --self-test` tanpa CSV privat atau server FS. Uji ini memeriksa contoh kontrak saja. Saat demo, beri label **sintetis** pada tampilan dan sertakan keterangan ini saat membagikan JSON.

Field yang diverifikasi:

| Field | Tipe | Arti |
| --- | --- | --- |
| `skenario` | string | Echo filter skenario |
| `periode` | string | Echo filter periode (kosong = ALL) |
| `kamar` | string | Echo input mentah `kamar` (lihat *Konvensi* di bawah) |
| `penerimaan_sewa` | number (Rp) | KPI 1: total nominal_bayar APPROVED pada bulan tgl_bayar |
| `tunggakan_tercatat` | number (Rp) | KPI 2: sisa_tagihan semua tagihan dalam filter |
| `persen_tepat_waktu` | number 0–1 atau `null` | KPI 3: rasio tagihan lunas ≤ jatuh tempo |
| `hari_keterlambatan_rata_rata` | number atau `null` | KPI 4: rata-rata hari telat (hanya tagihan telat) |
| `jumlah_tagihan_eligible` | int | Penyebut KPI 3–4 |
| `jumlah_tagihan_telat` | int | Pembilang telat |

## Aturan semantik

- Bila `jumlah_tagihan_eligible = 0`, `persen_tepat_waktu` dan `hari_keterlambatan_rata_rata` dikirim sebagai `null` (bukan 0) agar dashboard dapat menampilkan "tidak ada data".
- Filter periode berlaku berbeda per KPI: KPI 1 = bulan `tgl_bayar`; KPI 2–4 = `periode_bulan`. Ini disengaja, lihat `reports/kpi_definitions.md`.
- Sumber data direfresh saat `payments_clean.csv` diperbarui; FS cukup memanggil ulang endpoint, tidak perlu menyimpan angka statis.

## Konvensi kode kamar

- DS menggunakan format `A1`; web menyimpan dan mengembalikan format `A-01`.
- `normalizeRoomNumber()` di FS menerima keduanya dan menormalkan ke `A-01` sebelum query SQL.
- Field `kamar` pada **respons KPI** meng-echo input mentah (mis. `A1` bila dikirim `A1`).
- Field `available_rooms` di `/dashboard/summary` selalu mengembalikan format `A-01` (dari kolom `rooms.no_kamar`).

## Known divergences (pending FS-side decision)

Temuan berikut adalah perbedaan perilaku yang sudah diverifikasi dan belum diselesaikan.
Selisih angka antara DS dan FS terjadi pada kondisi data tertentu.

**(i) 39 baris merged-payment dikecualikan DS tapi bisa masuk KPI 1 FS**

DS mengecualikan baris `tanggal_pembayaran_gabungan` dari seluruh penghitungan.
FS menetapkan `payments.tgl_bayar` dengan fallback ke tanggal terakhir gabungan
(`import-ds.js` baris ±264–267), sehingga baris ini memiliki `tgl_bayar IS NOT NULL`
dan ikut masuk filter bulan KPI 1 FS saat filter `periode` aktif.
Flag `is_merged_payment_date` tersedia di skema (`schema.sql` baris 88) dan
sudah dikecualikan dari KPI 3–4 (`dashboard.routes.js` baris ±101–102),
tetapi **belum** dikecualikan dari KPI 1 (`dashboard.routes.js` baris ±37–49).

**(ii) Definisi monthly_trend berbeda antara /dashboard/summary dan DS monthly_receipts**

`/dashboard/summary` menghitung `monthly_trend` sebagai
`SUM(invoices.total_terbayar)` dikelompokkan per `periode_bulan`
(`dashboard.routes.js` baris ±265–282).
DS `monthly_receipts()` menjumlahkan `nominal_alokasi_sewa` per bulan
`tanggal_pembayaran` (`src/payment_metrics.py` baris ±107–111).
Kolom berbeda, dimensi waktu berbeda — deret waktu kedua sisi tidak sebanding langsung.

**(iii) KPI 3–4 FS menghitung tagihan BELUM_BAYAR/SEBAGIAN sebagai eligible; DS tidak**

FS menghitung tagihan `BELUM_BAYAR` dan `SEBAGIAN` yang melewati jatuh tempo
sebagai "telat" dan memasukkannya ke `jumlah_tagihan_eligible`
(`dashboard.routes.js` baris ±100–149).
DS `compute_kpis()` hanya menggunakan tagihan yang sudah lunas (`lastpay` tidak null)
(`src/payment_metrics.py` baris ±83–92).
Untuk data `umkm_clean` yang seluruhnya berstatus LUNAS, perbedaan ini tidak
menghasilkan selisih angka. Akan menyebabkan selisih bila ada tagihan manual
yang belum lunas di database FS.

**(iv) Re-import DELETE di import-ds.js tidak mencakup rooms dan tenants**

`import-ds.js` membersihkan data lama dengan:
```
DELETE FROM payments WHERE data_source = 'umkm_clean'
DELETE FROM invoices WHERE data_source = 'umkm_clean'
```
(`import-ds.js` baris ±285–287).
Tabel `rooms` dan `tenants` tidak dihapus; baris lama tetap ada bila ada perubahan
struktur kamar atau penghuni di file DS.

**(v) Verifikasi import-ds.js menggunakan SUM(total_terbayar), bukan SUM(nominal_bayar)**

Verifikasi pasca-import di `import-ds.js` menghitung penerimaan sewa sebagai
`SUM(total_terbayar)` dari tabel `invoices` (`import-ds.js` baris ±398–404),
bukan `SUM(nominal_bayar)` dari tabel `payments`.
Selain itu, kolom `due_date_status` memetakan semua nilai non-`'asumsi'` ke
string `'excel'` (`import-ds.js` baris ±227, 242), terlepas dari nilai asli
di file DS.
