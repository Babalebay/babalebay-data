# Kamus Data Awal Pembayaran Kos Babalebay

Pemetaan ini memakai dua berkas Excel untuk periode 2021–2025. Nomor lembar mengikuti urutan tab, mulai dari 1. Posisi kolom bisa bergeser, jadi cek judul kolom dan blok transaksi sebelum mengambil data. Rincian berkas ada di [inventaris sumber](source_inventory.md).

## Pemetaan kolom

| Kolom hasil | Tipe | Kolom atau bagian sumber | Aturan pengisian |
| --- | --- | --- | --- |
| `kode_kamar` | Teks | `PERINCIAN` (C) jika baris menyebut kamar. Daftar `KAMAR` atau `No Kamar` (A) ada di `SRC-001` lembar 51–52 dan `SRC-002` lembar 22–23. | Cocokkan dengan daftar kamar. Simpan sebagai teks agar awalan dan nol di depan tetap utuh. Kosongkan jika kodenya belum jelas. |
| `periode_tagihan` | Bulan (`YYYY-MM`) | Judul bulan pada lembar dan `KETERANGAN` yang menyebut periode sewa. | Isi kalau sumber mengaitkan tagihan dengan bulan sewa. Gunakan tanggal transaksi dan bulan lembar untuk menelusuri sumber. Jika periode masih meragukan, biarkan kosong. |
| `nominal_tagihan` | Desimal (rupiah) | `Harga` (F). Cek `PERINCIAN` dan `KETERANGAN` untuk konteksnya. | Isi kalau pembukuan mencatat jumlah yang ditagih untuk kamar dan bulan itu. Kalau sumber hanya mencatat tarif atau uang masuk, biarkan kosong. |
| `tanggal_pembayaran` | Tanggal (`YYYY-MM-DD`) | `DATE` (B) di blok utama atau `DATE` (O) di blok kedua `SRC-001` lembar 13–14. | Ambil tanggal dari baris penerimaan sewa. Kalau tanggal kosong atau meragukan, biarkan kosong. |
| `nominal_pembayaran` | Desimal (rupiah) | `DEBET`, `DEBET KAMAR`, atau `DEBIT` (biasanya G, atau T di blok kedua `SRC-001` lembar 13–14). | Ambil uang masuk yang tercatat sebagai pembayaran sewa. Pisahkan deposit, penerimaan lain, dan pengeluaran. Lewati subtotal, saldo, serta rekap agar transaksi dihitung sekali. |
| `tanggal_jatuh_tempo` | Tanggal (`YYYY-MM-DD`), boleh kosong | Catatan jatuh tempo di `KETERANGAN` (J), misalnya `SRC-001` lembar 5, 8, 13, dan 28. | Isi jika bukti di sumber cukup untuk memastikan tanggal lengkap tagihan itu. Jika catatan hanya menyebut hari, tanggalnya meragukan, atau tidak ada catatan, simpan `null` dan tampilkan **Tidak diketahui**. |
| `status_pembayaran` | Kategori `lunas`, `parsial`, `tidak_diketahui` | Nominal tagihan dan total pembayaran yang cocok dengan tagihan itu. | Untuk tagihan dengan nominal positif yang sudah diverifikasi, pakai `lunas` jika totalnya sama dengan tagihan atau `parsial` jika totalnya positif dan masih kurang. Pakai `tidak_diketahui` jika nominal belum jelas, pembayaran belum cocok, atau pembayaran berlebih masih dicek. |
| `status_persetujuan` | Kategori `disetujui`, `ditolak`, `tidak_diketahui` | Kolom khusus persetujuan belum ditemukan. Di `SRC-002`, `M.PAYMENT` dan `Methode payment` mencatat metode pembayaran. Catatan status juga muncul di bagian kamar. | Catat persetujuan terpisah dari status pembayaran. Isi `disetujui` atau `ditolak` jika ada bukti untuk pembayaran itu. Kalau buktinya belum tercatat, pakai `tidak_diketahui`. |

## Pencocokan dan keterbatasan sumber

- Cocokkan lewat rujukan transaksi atau lewat kamar, periode sewa, dan `id_penghuni` internal yang sudah dicek. Kalau petunjuknya hanya nominal yang sama atau tanggal berdekatan, cek lagi sebelum menetapkan status. Jika satu tagihan punya beberapa pembayaran yang cocok, jumlahkan dan hitung tiap transaksi sekali.
- Pembukuan bulanan mulai Desember 2021. Catatan meter air 2021 ada di lembar pendukung `SRC-001` lembar 49 dan `SRC-002` lembar 20.
- Ada beberapa versi Juli 2025. Simpan rujukan berkas, lembar, dan baris secara privat untuk membandingkannya sebelum menggabungkan data. Cek kamar, periode, atau nominal yang masih meragukan sebelum menghitung status.
- Saat menyiapkan data kerja dan materi untuk dibagikan, ikuti [aturan anonimisasi](anonymization_rules.md). Keluarkan informasi modal dan pengenal penghuni asli dari materi yang dibagikan.
