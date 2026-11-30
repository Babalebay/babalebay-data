# Catatan Cleaning Pembukuan Kos Babalebay

Minggu 2 · Bagus Uswanto

## Versi Juli 2025

Pakai **`SRC-001` lembar 45**. Semua 54 baris bisa dipasangkan dengan dua versi lain. Lima kolom utama (`NO`, `DATE`, `PERINCIAN`, `Harga`, dan debit) cocok dengan `SRC-002` lembar 1. `SRC-001` juga diterima lebih belakangan, pada 12 November 2026. Lihat [inventaris sumber](source_inventory.md).

Di `SRC-001` lembar 44, ada satu nilai `Harga` yang berbeda. Tanggal dan debit baris itu sama di ketiga versi. Kolom deposit terpisah pada lembar 44 kosong di semua baris berkode yang dicek. Lembar 45 punya delapan perbedaan `KETERANGAN` terhadap lembar 44 dan sepuluh terhadap `SRC-002` lembar 1. Lokasi perbedaannya dicatat untuk dicek dari sumber privat. Salinan Juli dari dua lembar lain dikeluarkan dari gabungan tanpa menimpa catatan asli.

## Sebelum dan sesudah

| Tahap | Baris | Catatan |
| --- | ---: | --- |
| Hasil assessment awal | 1.938 | Blok penerimaan pada 51 lembar bulanan. Tiga versi Juli menyumbang 162 baris. |
| Setelah pilih satu versi Juli | 1.830 | Dua salinan Juli dikeluarkan (108 baris). Tersisa 54 baris Juli dari lembar 45. |
| Masuk hasil cleaning | 1.493 | Baris penerimaan sewa dengan tanggal dan debit yang bisa dipakai. Termasuk 44 baris Juli. |
| Ditahan untuk cek ulang | 337 | Ada data yang masih perlu bukti atau pencocokan. Termasuk 10 baris Juli. |

| Temuan setelah pilih satu versi Juli | Tindakan dan alasan |
| --- | --- |
| 142 tanggal kosong, 115 tanggal berbentuk teks ambigu, dan 3 tanggal di luar 2021–2025 | Tahan barisnya. Tulis tanggal yang valid sebagai `YYYY-MM-DD`. Belum ada tanggal teks yang bisa dipastikan sebagai satu tanggal pembayaran. Pertahankan tanggal asli pada 68 penerimaan yang lintas bulan lembar. Simpan bulan lembar di `periode_lembar` untuk penelusuran. |
| 129 debit kosong, 5 debit berupa teks, dan 4 debit nol | Tahan barisnya. Simpan debit positif yang valid sebagai rupiah bulat. Nilai kosong atau teks tetap perlu dicek ke sumber. |
| Lima kunci berulang, mencakup 10 baris | Tahan kedua baris di tiap pasangan. Nomor atau kode, tanggal, rincian, dan debit sama. Cek bukti transaksi sebelum menentukan baris yang akan dipakai. |
| 89 baris memuat petunjuk deposit, biaya lain, atau modal. Tiga baris perlu verifikasi konteks sewa. | Tahan baris yang unsur sewanya belum bisa dipastikan. Jangan masukkan jumlah campuran ke penerimaan sewa. |
| 197 baris punya debit tanpa nomor atau kode pada lembar yang dipakai | Catat lokasi baris di daftar cek. Baris ini sudah berada di luar hitungan assessment utama. Banyak di antaranya berupa rekap atau hasil rumus. |
| 378 baris punya `Harga` dan debit positif yang berbeda. Empat catatan menyebut jatuh tempo. Satu baris tercatat sudah dibayar dengan debit berbeda dari `Harga`. | Pada proses ini, perbedaan ditandai untuk dicek. Periode tagihan, nominal tagihan, dan jatuh tempo masih kosong. Status pembayaran dan persetujuan diisi `tidak_diketahui` sesuai pemetaan yang dipakai saat itu. |
| 406 penerimaan lolos cek dengan kode kamar yang belum pasti | Biarkan kode kosong. Isikan kode hanya jika bisa dicocokkan ke daftar kamar. Gunakan baris ini untuk rekap penerimaan per tanggal. Cek kode sebelum menghitung rekap per kamar. |

Angka temuan bisa tumpang tindih karena satu baris dapat punya beberapa masalah. Januari–November 2021 masih hanya punya lembar pendukung. Gunakan hasil ini sebagai bagian penerimaan yang lolos cek. Baris yang ditahan perlu ditinjau sebelum menghitung total final.

## Klarifikasi setelah cleaning

Di contoh `SRC-002` lembar 12, judul pembukuan di `B56` menunjukkan periode tagihan, `Harga` (F) nominal tagihan, dan `DD` (E) hari jatuh tempo. Untuk tagihan yang sama, cocokkan semua tanggal dan debit pembayaran sebelum menentukan lunas atau parsial. Transaksi pembayaran yang sudah tercatat di Excel dianggap `disetujui`. Rincian dan pengecualian ada di [kamus data](data_dictionary.md#pemetaan-kolom).

Angka sebelum–sesudah di atas berasal dari proses cleaning sebelum klarifikasi ini. Pengolahan ulang 2021–2025 perlu mengecek posisi judul periode, validitas `DD`, dan baris cicilan yang merujuk ke tagihan yang sama.

## Berkas kerja internal

- Jalankan `python src/data_preparation.py` dari repo dengan `openpyxl` dan `msoffcrypto-tool` tersedia. Script membaca berkas asli dan meregenerasi kedua CSV di bawah.
- `data/processed/payments_clean.csv` berisi hasil cleaning. Nama, inisial, teks catatan, dan rincian modal dikeluarkan dari hasil. Bulan lembar tetap tersedia untuk menelusuri tanggal lintas bulan.
- `data/interim/cleaning_review.csv` berisi alasan dan lokasi baris untuk cek ulang. Kedua CSV tetap privat dan diabaikan Git. Untuk dibagikan ke AE/FS, ikuti [aturan anonimisasi](anonymization_rules.md) dan gunakan ringkasan atau data sintetis.
