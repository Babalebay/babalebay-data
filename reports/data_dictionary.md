# Kamus Data Pembayaran Kos Babalebay

Kamus ini menjelaskan kolom di `data/processed/payments_clean.csv` setelah pemetaan dari contoh Juni 2026 diterapkan ke pembukuan 2021–2025. Nomor lembar mengikuti urutan tab, mulai dari 1. Rincian berkas ada di [inventaris sumber](source_inventory.md).

## Pemetaan kolom

| Kolom hasil | Tipe | Kolom atau bagian sumber | Aturan pengisian |
| --- | --- | --- | --- |
| `sumber_lembar` | Teks | ID dari inventaris dan nomor lembar, misalnya `SRC-001/45`. | Pakai bersama kolom awal blok dan nomor baris untuk menelusuri transaksi. |
| `kolom_awal_blok` | Teks | Kolom `NO` di Excel. | `A` untuk blok utama, `N` untuk blok kedua di `SRC-001` lembar 13–14. |
| `baris` | Bilangan bulat | Nomor baris di lembar sumber. | Mengikuti nomor baris Excel. |
| `periode_lembar` | Bulan (`YYYY-MM`) | Bulan pembukuan dari lembar sumber. | Pakai untuk menelusuri lembar asal, termasuk jika pembayaran terjadi pada bulan lain. |
| `kode_kamar` | Teks | `NO` (A atau N) dan `PERINCIAN` (C atau P). Daftar kamar di kolom A tersedia di `SRC-001` lembar 51–52 dan `SRC-002` lembar 22–23. | Pakai `NO` jika cocok dengan daftar kamar. Jika belum cocok, cek kode dalam `PERINCIAN` dan judul blok. Untuk blok utama `SRC-001` periode Desember 2021–November 2023, petakan `1`–`19` ke `A1`–`A19` jika `NO` dan nomor di `PERINCIAN` sama serta huruf blok belum tercatat. Lihat [pemetaan historis](cleaning_log.md#pemetaan-kode-kamar-historis). Simpan kode sebagai teks dan kosongkan jika belum bisa dipastikan. |
| `tanggal_pembayaran` | Tanggal (`YYYY-MM-DD`), boleh kosong | `DATE` (B) di blok utama atau O di blok kedua `SRC-001` lembar 13–14. | Isi jika nominal penerimaan bisa dikaitkan dengan satu tanggal. Beberapa penerimaan dari satu baris sumber dapat berbagi rujukan jika nominal dan tanggal masing-masing diketahui. Jika masih gabungan, lihat `tanggal_pembayaran_gabungan`. Baris tanpa tanggal yang dapat dipastikan atau di luar 2021–2025 ditahan untuk cek ulang. |
| `nominal_pembayaran` | Bilangan bulat (rupiah) | `DEBIT` di G pada contoh Juni 2026. Di lembar lain header bisa berupa `DEBET` atau `DEBET KAMAR`, termasuk di T untuk blok kedua `SRC-001` lembar 13–14. | Simpan bagian debit yang dialokasikan ke sewa setelah memisahkan deposit dan komponen lain sesuai catatan Excel atau asumsi per baris. Refund dicatat terpisah. Lewati subtotal, saldo, dan rekap. |
| `periode_tagihan` | Bulan (`YYYY-MM`) | Judul pembukuan untuk periode tagihan, misalnya `B56` berisi `PEMBUKUAN Juni 2026` di `SRC-002` lembar 12. | Untuk tagihan yang tercakup judul itu, ambil bulan dan tahunnya, misalnya `2026-06`. Jika catatan mengaitkan pembayaran ke tagihan bulan lain, pakai periode tagihan yang dapat dipastikan. Biarkan kosong kalau kaitannya belum jelas. |
| `nominal_tagihan` | Desimal (rupiah) | `Harga` di F pada contoh Juni 2026. Di blok kedua `SRC-001` lembar 13–14, `Harga` ada di S, `PERINCIAN` di P, dan `KETERANGAN` di W. | Ambil `Harga` yang merujuk ke tagihan kamar dan periode terkait. Jika beberapa baris berisi cicilan untuk satu tagihan, hitung nominal tagihan itu sekali. |
| `tanggal_jatuh_tempo` | Tanggal (`YYYY-MM-DD`), boleh kosong | `DD` di E pada blok utama dan R pada blok kedua `SRC-001` lembar 13–14. Cek juga `KETERANGAN` jika ada catatan jatuh tempo. | Gabungkan angka hari dari `DD` dengan bulan dan tahun tagihan. Jika `DD` kosong, tidak valid, atau berbeda dari catatan, kosongkan kolom ini dan tandai untuk cek ulang. Penerimaan yang valid tetap masuk CSV. |
| `status_pembayaran` | Kategori `lunas`, `parsial`, `tidak_diketahui` | `Harga`, `DATE`, dan penerimaan sewa yang sudah dicocokkan ke tagihan yang sama. | Pakai `lunas` jika total penerimaan sewa setelah penyesuaian sama dengan nominal tagihan. Pakai `parsial` jika ada bukti cicilan, misalnya beberapa tanggal bayar untuk tagihan yang sama, dan total penerimaan sewa positif masih di bawah tagihan. Pakai `tidak_diketahui` jika alokasi atau status belum bisa ditetapkan. Rujukan asumsi ada di daftar cek. |
| `status_persetujuan` | Kategori `disetujui`, `ditolak`, `tidak_diketahui` | Transaksi pembayaran yang tercatat di pembukuan Excel. | Isi `disetujui` otomatis pada transaksi pembayaran yang lolos cek. Tahan baris dengan catatan penolakan untuk verifikasi. Catat persetujuan terpisah dari status lunas atau parsial. |
| `id_tagihan` | Teks, boleh kosong | Rujukan ke lembar, blok, dan baris pertama dari tagihan yang sudah dicocokkan. | Seluruh pembayaran yang cocok dengan satu tagihan mendapat ID yang sama. Nominal tagihan ditulis sekali pada baris pertama kelompok. |
| `tanggal_pembayaran_gabungan` | Daftar tanggal ISO, boleh kosong | Satu sel `DATE` yang memuat beberapa tanggal untuk satu nominal debit. | Simpan daftar tanggal dengan pemisah pipa dan catat nominal sewa sekali. Laporkan penerimaan gabungan terpisah dari rekap harian sampai nominal per tanggal diketahui. |

## Pencocokan dan keterbatasan sumber

- Penghuni baru membayar deposit awal Rp200.000. Deposit dikembalikan saat penghuni berhenti kos. Cocokkan `DP` dengan `KETERANGAN`, `AIR`, dan `DEPOSIT` sebelum menetapkan peruntukannya. Jika nilai yang sama tercantum di debit kamar dan kolom khusus deposit, gunakan keputusan per baris agar deposit dihitung sekali. Nilai `AIR Plan` adalah perkiraan. Pakai `Act` dan catatan transaksi untuk menilai potongan aktual.
- Cocokkan pembayaran lewat periode, kamar atau posisi blok, rincian, dan `Harga` yang konsisten. Pakai `tanggal_pembayaran` untuk rekap sewa harian. [Catatan asumsi per baris](cleaning_log.md#asumsi-untuk-10-kasus-terakhir) menjelaskan pemisahan sewa, deposit, refund, dan nominal tanpa alokasi. Cek `data/interim/cleaning_review.csv` untuk rujukan baris berdasarkan asumsi.
- CSV berisi penerimaan sewa yang lolos cek. Rekap tunggakan lengkap memerlukan daftar tagihan, termasuk yang belum dibayar.
- Pembukuan bulanan mulai Desember 2021. Catatan meter air 2021 ada di lembar pendukung `SRC-001` lembar 49 dan `SRC-002` lembar 20.
- Cleaning Juli 2025 memakai `SRC-001` lembar 45. Untuk hasil pengolahan ulang dan data yang masih perlu ditinjau, lihat [catatan cleaning](cleaning_log.md#hasil-pengolahan-ulang).
- Saat menyiapkan data kerja dan materi untuk dibagikan, ikuti [aturan anonimisasi](anonymization_rules.md). Keluarkan informasi modal dan pengenal penghuni asli dari materi yang dibagikan.

## Cek pemetaan dari lembar Juni 2026

- Di `SRC-002` lembar 12, kolom A berjudul `NO`, B `DATE`, E `DD`, F `Harga`, dan G `DEBIT`. Sel `B56` berisi judul pembukuan Juni 2026. Letak dan label kolom sudah dicocokkan pada 51 lembar sebelum [pengolahan ulang 2021–2025](cleaning_log.md#hasil-pengolahan-ulang).
- Rumus rekap pendapatan di `J42` mengambil nilai dari kolom G (`DEBIT`). Rumus rekap pengeluaran di `J43` mengambil dari kolom H (`KREDIT`). Pada baris penerimaan berkode dan bertanggal Excel yang diperiksa, 64 baris memiliki nilai positif di G dan tidak ada yang memiliki nilai positif di H. Pola rekap G untuk pendapatan dan H untuk pengeluaran juga terlihat di `SRC-001` pada Desember 2021 dan versi Juli 2025 yang dipakai.
- Di contoh Juni 2026, `DD` umumnya berisi angka hari. Pada empat catatan jatuh tempo yang ditemukan di periode 2021–2025, angka `DD` cocok dengan hari yang disebut di tiga catatan. Selesaikan perbedaan antara `DD` dan catatan sebelum membentuk tanggal lengkap.
