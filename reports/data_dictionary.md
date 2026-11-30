# Kamus Data Pembayaran Kos Babalebay

Kamus ini menjelaskan kolom di `data/processed/payments_clean.csv`, hasil cleaning pembukuan Excel 2021–2025. Nomor lembar mengikuti urutan tab, mulai dari 1. Rincian berkas ada di [inventaris sumber](source_inventory.md).

## Pemetaan kolom

| Kolom hasil | Tipe | Kolom atau bagian sumber | Aturan pengisian |
| --- | --- | --- | --- |
| `sumber_lembar` | Teks | ID dari inventaris dan nomor lembar, misalnya `SRC-001/45`. | Pakai bersama kolom awal blok dan nomor baris untuk menelusuri transaksi. |
| `kolom_awal_blok` | Teks | Kolom `NO` di Excel. | `A` untuk blok utama, `N` untuk blok kedua di `SRC-001` lembar 13–14. |
| `baris` | Bilangan bulat | Nomor baris di lembar sumber. | Mengikuti nomor baris Excel. |
| `periode_lembar` | Bulan (`YYYY-MM`) | Bulan pembukuan dari lembar sumber. | Dipakai untuk penelusuran. Untuk rekap kas berdasarkan waktu pembayaran, pakai `tanggal_pembayaran`. Isi `periode_tagihan` hanya jika ada bukti yang mengaitkan tagihan dengan bulan sewa. |
| `kode_kamar` | Teks | `NO` (A atau N) dan `PERINCIAN` (C atau P). Daftar kamar di kolom A tersedia di `SRC-001` lembar 51–52 dan `SRC-002` lembar 22–23. | Pakai `NO` jika cocok dengan daftar kamar. Jika belum cocok, cek kode di teks seperti `Kamar Kos #...` pada `PERINCIAN`, dengan judul blok sebagai petunjuk jika kode hanya berupa angka. Simpan kode yang cocok sebagai teks. Kosongkan jika belum pasti. |
| `tanggal_pembayaran` | Tanggal (`YYYY-MM-DD`) | `DATE` (B) di blok utama atau O di blok kedua `SRC-001` lembar 13–14. | Simpan tanggal penerimaan yang bisa dipastikan. Baris bertanggal kosong, ambigu, atau di luar 2021–2025 ditahan untuk cek ulang. |
| `nominal_pembayaran` | Bilangan bulat (rupiah) | `DEBET`, `DEBET KAMAR`, atau `DEBIT` (biasanya G, atau T di blok kedua `SRC-001` lembar 13–14). | Simpan debit positif yang bisa dikaitkan dengan penerimaan sewa. Pisahkan deposit, penerimaan lain, dan pengeluaran. Lewati subtotal, saldo, dan rekap. |
| `periode_tagihan` | Bulan (`YYYY-MM`) | Bukti periode sewa pada tagihan atau catatan yang merujuk padanya. | Isi jika sumber mengaitkan tagihan dengan bulan sewa. Gunakan tanggal transaksi dan bulan lembar untuk penelusuran. |
| `nominal_tagihan` | Desimal (rupiah) | `Harga` (F), dibaca bersama `PERINCIAN` dan `KETERANGAN`. Di blok kedua `SRC-001` lembar 13–14, ketiganya ada di S, P, dan W. | Isi jika pembukuan mendukung jumlah yang ditagih untuk kamar dan periode itu. Jika yang tercatat hanya tarif atau uang masuk, biarkan kosong. |
| `tanggal_jatuh_tempo` | Tanggal (`YYYY-MM-DD`), boleh kosong | Catatan jatuh tempo di `KETERANGAN`, misalnya kolom J di `SRC-001` lembar 5, 8, 13, dan 28. Posisi kolom bisa bergeser sesuai blok. | Isi jika tanggal lengkap untuk tagihan itu bisa dipastikan. Jika bukti belum cukup, biarkan sel CSV kosong dan tampilkan **Tidak diketahui**. |
| `status_pembayaran` | Kategori `lunas`, `parsial`, `tidak_diketahui` | Nominal tagihan dan total pembayaran yang cocok dengan tagihan itu. | Untuk tagihan dengan nominal positif yang sudah diverifikasi, pakai `lunas` jika totalnya sama dengan tagihan atau `parsial` jika totalnya positif dan masih kurang. Pakai `tidak_diketahui` jika nominal belum jelas, pembayaran belum cocok, atau pembayaran berlebih masih dicek. |
| `status_persetujuan` | Kategori `disetujui`, `ditolak`, `tidak_diketahui` | Kolom khusus persetujuan belum ditemukan. Di `SRC-002`, `M.PAYMENT` dan `Methode payment` mencatat metode pembayaran. Catatan status juga muncul di bagian kamar. | Catat persetujuan terpisah dari status pembayaran. Isi `disetujui` atau `ditolak` jika ada bukti untuk pembayaran itu. Kalau buktinya belum tercatat, pakai `tidak_diketahui`. |

## Pencocokan dan keterbatasan sumber

- Cocokkan lewat rujukan transaksi atau lewat kamar, periode sewa, dan `id_penghuni` internal yang sudah dicek. Kalau petunjuknya hanya nominal yang sama atau tanggal berdekatan, cek lagi sebelum menetapkan status. Jika satu tagihan punya beberapa pembayaran yang cocok, jumlahkan dan hitung tiap transaksi sekali.
- Pembukuan bulanan mulai Desember 2021. Catatan meter air 2021 ada di lembar pendukung `SRC-001` lembar 49 dan `SRC-002` lembar 20.
- Cleaning Juli 2025 memakai `SRC-001` lembar 45. Hasil saat ini memuat 1.493 baris penerimaan, termasuk 406 dengan kode kamar kosong. Kolom periode tagihan, nominal tagihan, dan jatuh tempo masih kosong. Status pembayaran dan persetujuan masih `tidak_diketahui`. Lihat [catatan cleaning](cleaning_log.md) untuk rincian sebelum–sesudah.
- Saat menyiapkan data kerja dan materi untuk dibagikan, ikuti [aturan anonimisasi](anonymization_rules.md). Keluarkan informasi modal dan pengenal penghuni asli dari materi yang dibagikan.

## Cek pemetaan dari lembar Juni 2026

- Di `SRC-002` lembar 12, kolom A berjudul `NO`, B `DATE`, E `DD`, dan F `Harga`. Sel `B56` berisi judul pembukuan Juni 2026. Pakai judul sebagai bulan lembar. Cek kaitan ke bulan sewa sebelum mengisi periode tagihan, terutama untuk cicilan dan pembayaran lintas bulan.
- Rumus rekap pendapatan di `J42` mengambil nilai dari kolom G (`DEBIT`). Rumus rekap pengeluaran di `J43` mengambil dari kolom H (`KREDIT`). Pada baris penerimaan berkode dan bertanggal Excel yang diperiksa, 64 baris memiliki nilai positif di G dan tidak ada yang memiliki nilai positif di H. Pola rekap G untuk pendapatan dan H untuk pengeluaran juga terlihat di `SRC-001` pada Desember 2021 dan versi Juli 2025 yang dipakai.
- Kolom `DD` bisa dipakai sebagai petunjuk angka hari. Pada empat catatan jatuh tempo yang ditemukan di periode 2021–2025, angka `DD` cocok dengan hari yang disebut di tiga catatan. Cek bulan dan tahun tagihan serta selesaikan perbedaan antara `DD` dan catatan sebelum membentuk tanggal lengkap.
- Cocokkan pembayaran ke tagihan sebelum menjumlahkannya. Jumlah yang sama dengan nominal tagihan berarti lunas. Jumlah positif yang lebih kecil berarti parsial. Kelebihan bayar perlu dicek. Aturan untuk mengisi `disetujui` dari pembayaran yang tercatat perlu dipastikan cakupannya untuk data historis.
