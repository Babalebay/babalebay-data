# Aturan Anonimisasi Data Penghuni Kos Babalebay

Pemilik mengizinkan penggunaan data lewat WhatsApp pada 13 November 2026. Nama penghuni pakai inisial dan informasi modal disembunyikan. Izin `IZIN-001` tercatat di [inventaris pembukuan](source_inventory.md).

## Data kerja tim DS

- Kerjakan dari salinan. Simpan berkas asli, salinan, dan daftar pemetaan ID di tempat privat dengan akses sesuai kebutuhan tim DS. Inisial dan ID masih bisa ditelusuri lewat sumber atau daftar itu.
- Untuk tampilan internal, ambil huruf pertama tiap kata nama dan pakai huruf kapital. Contoh sintetis `Rina Putri` jadi `RP`, dan `Rina` jadi `R`. Kalau nama kosong, biarkan inisial kosong.
- Beri tiap penghuni satu `id_penghuni` yang unik dan tetap, misalnya `PH-0001`. Pakai ID yang sama setelah catatannya cocok di sumber privat. Dua penghuni dengan inisial sama tetap punya ID berbeda. Kalau masih ragu, tandai untuk dicek sebelum menggabungkan catatan.
- Buang nama lengkap, kontak, alamat pribadi, nomor identitas, rekening, dan bukti transfer dari salinan kerja. Cek juga catatan bebas dan lampiran.
- Keluarkan informasi modal dari salinan kerja dan materi proyek. Cek baris, kolom, rumus, subtotal, dan grafik yang bisa menunjukkan nilainya. Kalau modal dan pembayaran sewa tercampur, pakai bagian sewa hanya jika bisa dipisahkan dengan jelas dari sumber. Jika belum bisa, keluarkan angka campuran itu dari hasil.

## Demo dan handoff ke AE/FS

Pakai ringkasan atau data sintetis. Ringkas data asli tanpa menampilkan catatan per penghuni. Keluarkan inisial, `id_penghuni` asli, dan tabel pemetaan dari materi yang dibagikan. Pakai ID buatan untuk contoh dan beri label **sintetis** di berkas dan tampilan demo.

## Cek sebelum berbagi

- Cek tabel, grafik, hasil filter, dan berkas ekspor, termasuk lembar tersembunyi, rumus, dan komentar. Pastikan informasi modal dan pengenal penghuni asli sudah dikeluarkan.
- Pada ringkasan data asli, coba filter kamar dan tanggal serta bandingkan subtotal. Kalau kombinasi filter atau kelompok kecil bisa menunjukkan pembayaran seorang penghuni, gabungkan kategori atau hapus rincian itu sebelum berbagi.
