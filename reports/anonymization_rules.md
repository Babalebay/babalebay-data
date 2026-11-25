# Aturan Anonimisasi Data Penghuni Kos Babalebay

Izin pemilik melalui WhatsApp pada 13 November 2026 menetapkan bahwa nama penghuni ditulis sebagai inisial dan informasi modal disembunyikan. Rujukan izin `IZIN-001` tercatat di [inventaris pembukuan](source_inventory.md).

## Data kerja internal tim Data Science

Salinan yang memuat inisial dan ID tetap bersifat privat karena identitas dapat ditelusuri melalui sumber atau daftar pemetaan.

- Buat salinan kerja dari pembukuan asli. Simpan sumber asli, daftar pemetaan penghuni, dan salinan kerja di lokasi privat dengan akses sesuai kebutuhan tim DS.
- Ubah nama menjadi huruf pertama setiap kata, dalam huruf kapital. Contoh sintetis `Rina Putri` menjadi `RP` dan `Rina` menjadi `R`. Biarkan inisial kosong jika nama sumber kosong. Gunakan inisial sebagai label tampilan internal.
- Berikan `id_penghuni` yang unik dan stabil, misalnya `PH-0001`. Gunakan ID yang sama untuk setiap catatan milik penghuni yang sama setelah identitasnya diverifikasi di sumber privat. Berikan ID berbeda kepada penghuni dengan inisial yang sama. Tandai pencocokan yang meragukan untuk ditinjau sebelum menggabungkan catatan.
- Keluarkan nama lengkap, kontak, alamat pribadi, nomor identitas, rekening, dan bukti transfer dari salinan kerja. Periksa juga teks bebas dan lampiran untuk informasi pengenal yang tersisip.
- Keluarkan informasi modal dari salinan kerja dan semua materi proyek, termasuk baris atau kolom modal serta rumus, subtotal, dan grafik yang dapat mengungkap nilainya. Untuk angka yang mencampur modal dan pembayaran sewa, gunakan komponen pembayaran yang dapat dipisahkan dari sumber. Jika pemisahannya belum bisa diverifikasi, keluarkan angka campuran itu dari hasil.

## Demo dan handoff ke AE/FS

- Gunakan ringkasan atau data sintetis. Pada ringkasan data asli, tampilkan agregat pembayaran pada tingkat yang tidak mengungkap catatan individu. Gabungkan kategori atau hilangkan rincian jika penyaringan berdasarkan kamar, tanggal, atau kelompok kecil bisa mengungkap pembayaran seorang penghuni.
- Hilangkan inisial, `id_penghuni` internal, dan tabel pemetaan dari materi yang dibagikan. Nilai pengenal pada data sintetis dibuat khusus untuk contoh. Tandai data tersebut sebagai **sintetis** di berkas dan tampilan demo.

## Pemeriksaan sebelum berbagi

- Periksa hasil akhir yang akan diterima pengguna, termasuk tabel, grafik, hasil filter, ekspor, lembar tersembunyi, rumus, dan komentar jika ada. Pastikan informasi modal dan pengenal penghuni asli sudah dikeluarkan dari materi tersebut.
- Untuk ringkasan dari data asli, periksa juga apakah kombinasi filter atau perbandingan subtotal dapat mengungkap catatan penghuni. Perbaiki hasil yang masih mengungkap data tersebut sebelum dibagikan.
