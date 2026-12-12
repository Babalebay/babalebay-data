# Aturan Anonimisasi Data Penghuni Kos Babalebay

Pemilik mengizinkan penggunaan data lewat WhatsApp pada 13 November 2026. Nama penghuni pakai inisial dan informasi modal disembunyikan. Izin `IZIN-001` tercatat di [inventaris pembukuan](source_inventory.md).

## Data kerja tim DS

Aturan inisial dan ID di bawah berlaku bila pencocokan internal membutuhkannya. CSV final tidak menyimpan nama, inisial, maupun ID penghuni. Kode kamar, tanggal, dan lokasi baris Excel masih bisa mengarah ke penghuni bila digabungkan dengan sumber lain.

- Kerjakan dari salinan. Simpan berkas asli, salinan, dan daftar pemetaan ID di tempat privat dengan akses sesuai kebutuhan tim DS. Inisial dan ID masih bisa ditelusuri lewat sumber atau daftar itu.
- Untuk tampilan internal, ambil huruf pertama tiap kata nama dan pakai huruf kapital. Contoh sintetis `Rina Putri` jadi `RP`, dan `Rina` jadi `R`. Kalau nama kosong, biarkan inisial kosong.
- Beri tiap penghuni satu `id_penghuni` yang unik dan tetap, misalnya `PH-0001`. Pakai ID yang sama setelah catatannya cocok di sumber privat. Dua penghuni dengan inisial sama tetap punya ID berbeda. Kalau masih ragu, tandai untuk dicek sebelum menggabungkan catatan.
- Buang nama lengkap, kontak, alamat pribadi, nomor identitas, rekening, dan bukti transfer dari salinan kerja. Cek juga catatan bebas dan lampiran.
- Keluarkan informasi modal dari salinan kerja dan materi proyek. Cek baris, kolom, rumus, subtotal, dan grafik yang bisa menunjukkan nilainya. Kalau modal dan pembayaran sewa tercampur, pakai bagian sewa hanya jika bisa dipisahkan dengan jelas dari sumber. Jika belum bisa, keluarkan angka campuran itu dari hasil.

## Demo dan handoff ke AE/FS

Batasi akses repo privat ke DS. Untuk demo dan penerima di luar DS, pakai ringkasan yang aman atau data sintetis. Ringkas data asli tanpa menampilkan catatan per penghuni. Keluarkan inisial, `id_penghuni` asli, dan tabel pemetaan dari materi yang dibagikan. Pakai ID buatan untuk contoh dan beri label **sintetis** di berkas dan tampilan demo.

## Cek sebelum berbagi

- Cek tabel, grafik, hasil filter, dan berkas ekspor, termasuk lembar tersembunyi, rumus, dan komentar. Pastikan informasi modal dan pengenal penghuni asli sudah dikeluarkan.
- Pada ringkasan data asli, coba filter kamar dan tanggal serta bandingkan subtotal. Kalau kombinasi filter atau kelompok kecil bisa menunjukkan pembayaran seorang penghuni, gabungkan kategori atau hapus rincian itu sebelum berbagi.

## Hasil audit 12 Desember 2026

Pemeriksaan mencakup berkas yang dilacak Git di salinan lokal, laporan, contoh integrasi, keluaran notebook yang tersimpan dan kode prototipe. Tidak ditemukan nama penghuni asli, kontak pribadi, nilai modal atau bukti transfer dalam materi yang diperiksa. Empat folder privat hanya melacak `.gitkeep`. Pemeriksaan nama berkas dalam riwayat Git lokal juga tidak menemukan CSV privat atau pembukuan Excel. Audit ini tidak memverifikasi pengaturan akses GitHub, penerima tautan OneDrive, aplikasi FS yang berjalan, atau materi di luar repo.

| Materi | Keputusan |
| --- | --- |
| Log cleaning, validasi 20 tagihan, notebook 02–03 dan laporan per kamar | Khusus DS. Kombinasi kamar, tanggal, sumber dan nominal memungkinkan penelusuran. Jangan bagikan tangkapan layar atau keluaran notebook tersebut. |
| Prototipe Streamlit dan uji paritas dengan server | Gunakan secara internal. Prototipe membaca CSV privat dan menyediakan filter kamar. Untuk demo eksternal, gunakan contoh sintetis di bawah. |
| [Tujuh tagihan fiktif](../data/synthetic/README.md) dan [contoh JSON FS](../integrations/dashboard_contract.md) | Boleh untuk demo berlabel sintetis. Contoh JSON sebelumnya memakai agregat historis. Versi audit memakai tiga tagihan fiktif Juli dan bisa diuji tanpa data privat. |
| [Contoh pertanyaan AE](../integrations/intent_schema.md#contoh-sintetis) | Contoh fiktif boleh ditampilkan. Tiga split lengkap tetap melalui OneDrive privat AE. |

Sebelum demo, buka hanya materi yang dipilih untuk audiens tersebut. Jika agregat bisa dipakai untuk menyimpulkan transaksi individu lewat filter atau pengurangan subtotal, gunakan contoh sintetis. Jangan membuka akses repo atau membagikan riwayat Git sebagai paket demo.
