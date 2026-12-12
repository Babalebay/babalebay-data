# Catatan Cleaning Pembukuan Kos Babalebay

Minggu 2 · Bagus Uswanto

CSV terbaru memuat **1.551 baris dari 1.539 baris sumber**. Lihat [kelengkapan alokasi sewa dan jatuh tempo](#kelengkapan-alokasi-sewa-dan-jatuh-tempo) untuk rincian asumsi dan angka dashboard.

## Versi Juli 2025

Pakai **`SRC-001` lembar 45**. Semua 54 baris bisa dipasangkan dengan dua versi lain. Lima kolom utama (`NO`, `DATE`, `PERINCIAN`, `Harga`, dan debit) cocok dengan `SRC-002` lembar 1. `SRC-001` juga diterima lebih belakangan, pada 12 November 2026. Lihat [inventaris sumber](source_inventory.md).

Di `SRC-001` lembar 44, ada satu nilai `Harga` yang berbeda. Tanggal dan debit baris itu sama di ketiga versi. Kolom deposit terpisah pada lembar 44 kosong di semua baris berkode yang dicek. Lembar 45 punya delapan perbedaan `KETERANGAN` terhadap lembar 44 dan sepuluh terhadap `SRC-002` lembar 1. Lokasi perbedaannya dicatat untuk dicek dari sumber privat. Salinan Juli dari dua lembar lain dikeluarkan dari gabungan tanpa menimpa catatan asli.

## Hasil cleaning awal

Angka di bagian ini berasal dari cleaning sebelum aturan pemetaan Juni 2026 diterapkan.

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
| 406 penerimaan lolos cek dengan nomor kamar tanpa huruf blok | Kode masih kosong pada cleaning awal. Semua nomor sudah dicocokkan pada [pemetaan kode kamar historis](#pemetaan-kode-kamar-historis). |

Angka temuan bisa tumpang tindih karena satu baris dapat punya beberapa masalah. Januari–November 2021 masih hanya punya lembar pendukung. Gunakan hasil ini sebagai bagian penerimaan yang lolos cek. Baris yang ditahan perlu ditinjau sebelum menghitung total final.

## Klarifikasi setelah cleaning

Di contoh `SRC-002` lembar 12, judul pembukuan di `B56` menunjukkan periode tagihan, `Harga` (F) nominal tagihan, dan `DD` (E) hari jatuh tempo. Untuk tagihan yang sama, cocokkan semua tanggal dan debit pembayaran sebelum menentukan lunas atau parsial. Transaksi pembayaran yang sudah tercatat di Excel dianggap `disetujui`. Rincian dan pengecualian ada di [kamus data](data_dictionary.md#pemetaan-kolom).

## Hasil pengolahan ulang

Bagian ini mencatat hasil sebelum [cek ulang 72 baris](#cek-ulang-72-baris).

Header `NO`, `DATE`, `PERINCIAN`, `DD`, `Harga`, dan debit dicek pada 51 lembar (53 blok). Judul `PEMBUKUAN` cocok dengan periode inventaris di 52 blok. Pada `SRC-001` lembar 24, judul di `B19` masih tertulis Oktober 2023. Periode November 2023 dipakai berdasarkan rekap pendapatan dan pengeluaran di `F5` dan `F6`. Versi Juli yang dipakai tetap lembar 45. Satu perbedaan `DD` antarversi Juli juga ditandai di daftar cek.

| Pemeriksaan | Sebelum | Sesudah |
| --- | ---: | ---: |
| Baris penerimaan yang lolos | 1.493 | 1.543 |
| Baris ditahan setelah pemilihan Juli | 337 | 293 |
| Penerimaan tanpa kode kamar | 406 | 0 |
| Baris dengan periode dan nominal tagihan terisi | 0 | 1.514 |
| Baris dengan jatuh tempo terisi | 0 | 1.487 |
| Baris berstatus `lunas` | 0 | 1.471 |
| Baris berstatus `parsial` | 0 | 0 |
| Baris berstatus pembayaran `tidak_diketahui` | 1.493 | 72 |
| Baris dengan pembayaran `disetujui` | 0 | 1.543 |

- Ada 42 baris sumber dengan beberapa tanggal bayar dan satu debit gabungan. Sebanyak 39 baris masih menggunakan `tanggal_pembayaran_gabungan` dan dilaporkan terpisah dari rekap harian. Tiga baris bisa dibagi berdasarkan tanggal dan nominalnya, yaitu `April '24` baris 55, `May '24` baris 52, dan `Sept '24` baris 53. Di Excel, 14 debit sama dengan `Harga`, 24 lebih besar, dan 4 belum punya pasangan tagihan yang pasti. Sepuluh kasus terakhir dari kelompok 24 debit ditangani dengan catatan Excel dan asumsi kerja.
- Jika cicilan muncul di beberapa baris, cocokkan ke tagihan yang sama lewat periode, kamar atau posisi blok, rincian, dan `Harga` yang konsisten. Simpan nominal tagihan sekali per `id_tagihan`. Sepuluh kandidat duplikat tetap ditahan. Lokasi baris sumber tersedia di daftar cek privat.
- Sebanyak 87 baris dengan catatan deposit, biaya lain, atau modal masih perlu dicek. Ada 31 tagihan yang perlu cek `DD`, 47 baris penerimaan dengan selisih yang perlu diverifikasi, dan 25 baris dengan periode tagihan yang belum pasti. Tagihan tanpa pembayaran dan Januari–November 2021 masih membutuhkan sumber yang sesuai untuk rekap tunggakan lengkap.

## Pemetaan kode kamar historis

Di `SRC-001` tab `Feb '24`, kolom `NO` (`A24:A42`) dan kolom kode di bagian deposit (`Q24:Q42`) memasangkan nomor `1`–`19` dengan `A1`–`A19`. Tab `Mar '24` memakai kode tersebut di `NO` pada baris yang sama.

Saya pakai pemetaan ini untuk blok utama `SRC-001` dari Desember 2021 hingga November 2023 saat nomor di `NO` sama dengan nomor dalam `PERINCIAN` dan belum ada huruf blok. Hasilnya 406 kode terisi, terdiri dari 19 baris di 2021, 213 di 2022, dan 174 di 2023.

Pada tahap pemetaan ini, perubahan hanya pada `kode_kamar`. Nominal pembayaran, nominal tagihan, dan status pembayaran sama pada setiap baris. Daftar cek cleaning berkurang dari 1.917 menjadi 1.511 entri setelah 406 tanda kode kamar diselesaikan.

## Tindak lanjut 24 debit gabungan di atas Harga

Pada 23 baris, rumus `DEBIT` menunjukkan dua atau tiga komponen yang jumlahnya sama dengan debit tercatat. Di sembilan baris, satu komponennya senilai `Harga`. Satu baris hanya mencatat total debit. Untuk semua 24 baris, tanggal-tanggal pembayaran berada dalam satu bulan.

Pencocokan memakai kamar dan rincian yang sama, dengan jendela dua bulan sebelum sampai dua bulan sesudah lembar asal. Ada 16 kasus dengan baris pembanding di bulan lain. Baris tersebut punya debit positif pada tanggal lain. Dalam jendela ini, penjumlahan `Harga` dari dua periode atau lebih belum menghasilkan kecocokan dengan debit gabungan. Rumus debit juga belum menunjukkan bulan tagihan untuk tiap komponen.

Kolom `KETERANGAN` ada di J untuk 20 baris dan di K untuk empat baris. Dari 24 baris, 18 punya catatan dan enam kosong. Sebelas catatan menyebut DP, refund, atau pindah kamar, dengan beberapa kategori tumpang tindih. Pada enam baris, angka dalam catatan cocok dengan salah satu komponen debit. Pada satu kasus, nominal yang tertulis sebagai DP sama persis dengan selisih antara debit dan `Harga`. Ini mempersempit pertanyaan menjadi bagaimana DP dicatat dan ke tagihan mana alokasinya.

Pemilik menjelaskan lewat WhatsApp bahwa debit di `SRC-001` tab `Dec '24`, baris 64, terdiri dari sewa sebesar `Harga` dan deposit sebesar DP di `J64`. Cleaning memasukkan bagian sewa saja dan menandai tagihan Desember sebagai `lunas`. Tanggal gabungan tetap dicatat sesuai isi sel sumber.

Enam catatan DP lainnya dicek terhadap selisih `DEBIT` dan `Harga` di Excel asli. Dua nominal DP tertulis berbeda dari selisih, tiga catatan hanya menyebut DP tanpa nominal, dan satu catatan mencampur keterangan DP serta refund sehingga nominal DP belum jelas. Untuk nominal yang tertulis sebagai DP, kecocokan persis hanya ditemukan di `Dec '24` baris 64. Hasil per baris ditandai di daftar privat untuk penelusuran.

Penghuni baru membayar deposit Rp200.000 dan menerima pengembalian Rp200.000 saat berhenti kos. Saya mencocokkan nominalnya dengan catatan per baris. Jika catatan belum cukup untuk mengaitkan nominal dengan deposit atau pengembaliannya, keputusan ditandai sebagai asumsi.

Di tab `Apr '25`, baris 24 dan 56 masing-masing mencatat Rp200.000 di `DEBET DEPOSIT`. Pada baris 24, `KREDIT DEPOSIT` Rp190.000 (`I24`) sesuai dengan catatan refund di `K24` dan `R24`, serta cocok dengan deposit Rp200.000 dikurangi `AIR Plan` Rp10.000. Refund ini dicatat terpisah dari sewa. Asumsi untuk `DEBET KAMAR` ada di tabel keputusan di bawah.

Pengecekan kolom `AIR`, `DEPOSIT`, dan catatan di sebelah kanan menemukan pola yang sama di `Dec '24` baris 59 dan 60. Rumus debit memuat `Harga` dan Rp200.000, `AIR` nol, dan tanggal masuk deposit cocok dengan salah satu tanggal bayar. Saya memisahkan deposit Rp200.000 per baris. Penerimaan sewa turun dari Rp1.700.000 menjadi Rp1.500.000 per baris, dengan penurunan total Rp400.000. Statusnya berubah dari `tidak_diketahui` menjadi `lunas`. Kedua baris tetap memiliki daftar tanggal gabungan.

Deposit Rp200.000 per baris dicatat dari pasangan `DATE IN` dan `PRICE` di `April '24` baris 55, `Jan '25` baris 31, dan `Feb '25` baris 63. Ketiga tanggal masuk juga tercatat di tab berikutnya.

Di `April '24` baris 55, bagian awal `J55` cocok dengan penghuni di tab Maret, yang sudah membayar Rp1.300.000 pada 1 Maret. Pembayaran Rp1.300.000 pada 1 April cocok dengan jatuh tempo pertama di `E55`. Penghuni itu kemudian tercatat di A16 pada 5 April. Riwayat kamar dan tab Mei mencatat penghuni berikutnya di D5 masuk 29 April dan keluar 23 Mei. Pembayaran 29 April Rp1.500.000 cocok dengan jatuh tempo kedua di `E55` dan deposit Rp200.000 di `S55`.

Debit gabungan Rp2.800.000 diproses menjadi dua penerimaan sewa April, masing-masing Rp1.300.000 pada 1 dan 29 April. Kedua tagihan memiliki ID dan jatuh tempo masing-masing serta berstatus `lunas`. Deposit Rp200.000 dicatat terpisah dari sewa.

Di `Jan '25` baris 31, catatan kas di `J31` menyebut Rp1.300.000, sesuai `Harga` di `F31`. Rumus `G31` menjumlahkan Rp1.300.000 dan Rp200.000. Tanggal masuk deposit 26 Januari di `R31–S31` cocok dengan riwayat kamar A8 dan muncul lagi di tab Februari. Setelah deposit dipisahkan, penerimaan sewa turun dari Rp1.500.000 menjadi Rp1.300.000 dan tagihan Januari berstatus `lunas`. Nominal per tanggal belum dirinci sehingga tanggal bayar 25 dan 28 Januari tetap disimpan sebagai tanggal gabungan.

Di `Feb '25` baris 63, `G63` memuat `Harga` C14 Rp1.600.000 dan deposit Rp200.000. `R63–S63` mencatat deposit masuk 25 Februari, sesuai tanggal masuk C14 di riwayat kamar. Setelah diproses ulang, penerimaan sewa turun dari Rp1.800.000 menjadi Rp1.600.000 dan tagihan Februari berstatus `lunas`. Tanggal gabungan 22 dan 25 Februari tetap tercatat.

Saya mencatat kredit Rp185.000 di `H63` sebagai asumsi refund deposit C12, terpisah dari sewa C14. `J63` menyebut refund terkait C12. Selisih Rp15.000 dicatat sebagai potongan tanpa rincian. Kredit Rp200.000 di `H61` punya catatan refund tersendiri di `J61`.

Refund Rp150.000 di `Jan '25` baris 31 (`H31`, `J31`) dan Rp180.000 di `Mar '25` baris 24 (`H24`, `J24`) dicatat terpisah di kolom `nominal_refund_rupiah` pada daftar cek privat. Nominal di `KREDIT` (H) cocok dengan catatan di `KETERANGAN` (J).

Saya mengonfirmasi bahwa kredit Rp196.000 di `Sept '24` baris 57 (`H57`) adalah pengembalian deposit Rp200.000 (`S57`) setelah potongan air Rp4.000 (`N57`). Tanggal keluar deposit di `T57` kosong. Komentar `W57` juga menyebut deposit Rp100.000 pada 27 September. Deposit Rp100.000 diasumsikan termasuk dalam `G57` dan dipisahkan dari sewa.

Enam refund yang didukung catatan Excel atau konfirmasi berjumlah Rp1.116.000, termasuk refund `Jul '24` baris 32 di luar 24 debit gabungan. Tiga refund berdasarkan asumsi berjumlah Rp521.000, terdiri dari Rp150.000 di `Sept '24` baris 53, Rp186.000 di `Dec '24` baris 85, dan Rp185.000 di `Feb '25` baris 63. Total refund tercatat Rp1.637.000.

Pengecekan tiga catatan potong deposit menemukan dua nominal deposit yang disebut langsung di komentar Excel. Keduanya dicatat di kolom `nominal_deposit_berdasarkan_komentar_rupiah` pada daftar cek privat. Tabel berikut merangkum temuan sebelum asumsi diterapkan.

| Baris | Bukti di Excel |
| --- | --- |
| `Dec '24` 85 | Komentar `V85` menyebut deposit Rp200.000 pada 26 Desember. `KREDIT` Rp186.000 berselisih Rp14.000 dari deposit tersebut. `AIR Plan` Rp3.500 dan `Act` kosong, sehingga selisih itu belum bisa dijelaskan. |
| `Jan '25` 41 | `AIR Plan` Rp7.500 disertai catatan potong deposit. `Act` dan `KREDIT` kosong. Catatan keluar deposit Rp200.000 di `T41–U41` bertanggal April 2024. Komentar `W41` bertanggal 6 Januari tanpa label deposit atau potongan. |
| `Feb '25` 66 | Komentar `U66` menyebut deposit Rp200.000 pada 8 Februari. `AIR Plan` Rp19.000, `Act` nol, dan `KREDIT` kosong. Nominal potongan aktual belum bisa diketahui. |

Enam kasus dengan selisih Rp200.000 dicek lagi lewat komentar sel dan tab bulan sebelum dan sesudah. Empat komentar menyebut deposit Rp200.000. Nominalnya dicatat terpisah di daftar cek privat. Alokasi sewa bisa ditetapkan untuk `May '24` baris 32, `Jul '24` baris 52, `Aug '24` baris 57, `Sept '24` baris 63, dan `Dec '24` baris 79.

| Baris | Hasil cek |
| --- | --- |
| `Jul '24` 52 | Komentar `W52` mencatat deposit Rp200.000 pada 16 Juli dan terulang di tab Agustus untuk penghuni yang sama. Rp200.000 cocok dengan selisih `G52` dan `Harga`. |
| `Aug '24` 57 | Komentar `V57` mencatat deposit Rp200.000 pada 21 Agustus, sesuai tanggal masuk D7 di riwayat kamar. Tab September mengulang komentar itu. |
| `Sept '24` 63 | Komentar `V63` mencatat deposit Rp200.000 pada 15 September, sesuai tanggal masuk D13 di riwayat kamar. Tab Oktober mengulang komentar itu, dengan debit dan `Harga` sama-sama Rp1.400.000. |
| `Dec '24` 79 | Komentar `Y79` mencatat deposit Rp200.000 pada 29 Desember untuk penghuni di baris 79. `G79` memuat deposit dan `Harga` Rp1.400.000. |
| `Feb '24` 64 | Catatan deposit eksplisit di tab Januari terkait penghuni lain. `S64` Februari mencatat Rp200.000 tanpa tanggal masuk. Kaitan dengan debit memakai asumsi kerja. |
| `May '24` 32 | `V32` berisi Rp200.000 dengan komentar 6 Mei, sesuai tanggal masuk penghuni baru di riwayat A9. Deposit 2 Maret di `R32–S32` berasal dari penghuni sebelumnya. |

Di `May '24` baris 32, `G32` menjumlahkan Rp1.200.000 sesuai `Harga` dan Rp200.000 sesuai deposit di `V32`. Tab Juni mengulang komentar 6 Mei untuk penghuni yang sama. Nilai `V32` Juni Rp20.000, sedangkan debit Juni sudah sama dengan `Harga` Rp1.200.000. Setelah deposit dipisahkan dari debit Mei, penerimaan sewa turun dari Rp1.400.000 menjadi Rp1.200.000 dan status berubah dari `tidak_diketahui` menjadi `lunas`. Tanggal bayar 4 dan 6 Mei tetap tercatat sebagai tanggal gabungan.

Kredit Rp200.000 di `H32` dicatat sebagai refund terpisah dari sewa. Catatan “Refound” di `J32` bertanggal 3 Mei dan merujuk penghuni sebelumnya, sesuai rincian penghuni di `April '24` baris 32. Nominalnya sama dengan deposit 2 Maret di `R32–S32`. `T32–U32` kosong. Catatan refund di `Jul '24` baris 32 merujuk penghuni yang masuk pada Mei.

Di `Jul '24` baris 52, debit Rp1.500.000 diproses menjadi sewa Rp1.300.000 dan deposit Rp200.000. Tagihan Juli berstatus `lunas`. Tanggal bayar 5 dan 16 Juli tetap tercatat sebagai tanggal gabungan karena nominal sewa per tanggal belum dirinci.

Saya mengasumsikan kredit Rp200.000 di `H52` Juli sebagai pengulangan refund di `Jun '24` baris 52 (`H52` dan `J52`). `T52–U52` menampilkan tanggal keluar deposit 12 Juni dan nominal yang sama di tab Juni, Juli, dan Agustus. Catatan kas Juli belum menunjukkan refund baru yang bisa dikaitkan dengan `H52`. Kolom nominal refund untuk baris Juli dibiarkan kosong agar jumlah itu tidak dihitung dua kali.

Di `Aug '24` baris 57, `K57` mengulang catatan harian Rp150.000 dari tab Juli yang mencatat penghuni lain. `G57` memuat dua komponen Rp500.000 dan Rp1.100.000, yang totalnya cocok dengan `Harga` Rp1.400.000 dan deposit Rp200.000 di `V57`. Setelah deposit dipisahkan, sewa tercatat Rp1.400.000 dan tagihan Agustus berstatus `lunas`. Tanggal bayar 13 dan 21 Agustus tetap tercatat sebagai tanggal gabungan.

Di `Sept '24` baris 63, `J63` mencatat DP tanggal 12 dan `G63` menjumlahkan Rp500.000 dan Rp1.100.000. Total Rp1.600.000 cocok dengan sewa Rp1.400.000 di `F63` dan deposit Rp200.000 di `V63`. Setelah deposit dipisahkan, penerimaan sewa turun menjadi Rp1.400.000 dan status berubah dari `tidak_diketahui` menjadi `lunas`. Tanggal bayar 12 dan 16 September tetap gabungan karena porsi sewa per tanggal belum dirinci. Tanggal 15 September berasal dari komentar deposit dan riwayat kamar.

Di `Dec '24`, catatan `J79` dan `J61` cocok dengan perpindahan penghuni sebelumnya dari D2 ke C12 pada 3 Desember. `K79` mencatat Rp700.000 tanggal 30 dengan peruntukan yang belum jelas. Debit `G79` terdiri dari Rp200.000 dan Rp1.400.000 dengan tanggal bayar 25 dan 29 Desember. Cleaning memisahkan deposit Rp200.000 dari debit tersebut. Penerimaan sewa turun dari Rp1.600.000 menjadi Rp1.400.000 dan statusnya berubah dari `tidak_diketahui` menjadi `lunas`. Kedua tanggal gabungan tetap tercatat.

Penelusuran kas `Dec '24` dan `Jan '25` (baris 104–159) belum menemukan transaksi yang bisa dipasangkan dengan Rp700.000 di `K79`. Nominal ini disimpan sebagai catatan tanpa alokasi di luar rekap penerimaan. Debit `G79` tetap menjadi dasar sewa dan deposit Desember.

Di `Sept '24` baris 53, `J53` mencatat penghuni lama keluar pada 28 September dan penghuni baru membayar Rp1.600.000 pada 29 September. Rincian penghuni lama cocok dengan tab Juli dan Agustus, saat `Harga` masing-masing Rp1.300.000. Di September, `F53` berisi `Harga` Rp1.400.000 untuk penghuni baru. Kedua berkas Excel belum menunjukkan tagihan September tersendiri untuk penghuni lama. Komentar `W53` mengaitkan deposit Rp200.000 pada 29 September dengan penghuni baru di tab Oktober.

| Tanggal | Alokasi hasil cleaning | Status pembayaran |
| --- | --- | --- |
| 2 September 2024 | Penerimaan sewa penghuni lama Rp1.300.000 | `lunas` berdasarkan asumsi tagihan September Rp1.300.000. |
| 29 September 2024 | Penerimaan sewa penghuni baru Rp1.400.000. Deposit Rp200.000 dicatat terpisah. | `lunas` sesuai `Harga` di `F53`. |

Debit gabungan Rp2.900.000 menjadi dua penerimaan sewa sebesar Rp2.700.000. Keduanya memakai rujukan baris sumber yang sama dengan tanggal pembayaran dan ID tagihan masing-masing. Setelah asumsi tagihan penghuni lama diterapkan, status penerimaan 2 September berubah dari `tidak_diketahui` menjadi `lunas`. Tanggal jatuh temponya masih kosong.

Saya mencatat kredit Rp150.000 di `H53` sebagai asumsi refund deposit Rp200.000 milik penghuni lama, terpisah dari sewa di daftar cek privat. Dari selisih Rp50.000, Rp10.000 diasumsikan sebagai potongan air sesuai `N53` dan Rp40.000 dicatat sebagai potongan tanpa rincian. Pengeluaran kas Rp7.000 di `H100` belum punya rujukan ke refund ini.

Catatan `J67` di `Nov '24` merujuk perpindahan dari A8 ke C18. `Oct '24` baris 31 mencatat sewa Rp1.200.000 di kamar asal. `Dec '24` baris 67 mencatat tagihan dan debit Rp1.500.000 di kamar tujuan. Deposit Rp200.000 bertanggal 28 Februari 2024 masih tercatat sepanjang perpindahan. Komentar `F31` November menyebut tambahan kasur Rp100.000 yang sudah termasuk dalam `Harga` A8.

Saya mengasumsikan komponen Rp100.000 di `G67` sebagai pembayaran air. Kolom `AIR Plan` dan `Act` di Excel bernilai nol. Asumsi dicatat di kolom `nominal_air_asumsi_rupiah` pada daftar cek privat. Setelah diproses ulang, sewa di `Nov '24` baris 67 turun dari Rp1.600.000 menjadi Rp1.500.000 dan status berubah dari `tidak_diketahui` menjadi `lunas` berdasarkan asumsi ini. Kedua tanggal pembayaran tetap tercatat.

### Kode unik QRIS

Saya mengonfirmasi bahwa Rp31 dan Rp94 per transaksi adalah kode unik QRIS. Setelah ketiga debit diproses ulang, nominal sewanya cocok dengan `Harga` dan status berubah dari `tidak_diketahui` menjadi `lunas`.

| Baris | Debit di Excel | Kode unik dipisahkan | Sewa hasil cleaning |
| --- | ---: | ---: | ---: |
| `Mar '25` 26 | Rp1.200.031 | Rp31 | Rp1.200.000 |
| `Apr '25` 26 | Rp1.200.031 | Rp31 | Rp1.200.000 |
| `Apr '25` 86 | Rp1.400.188 | Rp188 (2 × Rp94) | Rp1.400.000 |

Daftar tanggal gabungan tetap tercatat. Pemisahan kode unik mengurangi total penerimaan sewa Rp250. Nominal per baris dicatat di kolom `nominal_kode_unik_qris_rupiah` pada daftar cek privat.

### Asumsi untuk 10 kasus terakhir

Saya memakai `KETERANGAN`, `AIR`, dan `DEPOSIT` sebagai rujukan. Asumsi di bawah dipakai untuk cleaning internal dan ditandai di daftar cek privat. Tanggal bayar tetap mengikuti hasil pembacaan Excel. Nominal yang belum bisa dipasangkan ke kas atau tagihan disimpan di daftar cek.

| Tab dan baris | Keputusan |
| --- | --- |
| `Feb '24` 64 | Selisih Rp200.000 diasumsikan sebagai deposit sesuai nominal `S64`. Sewa Februari D14 Rp1.300.000. |
| `Sept '24` 53 | Sewa lama Rp1.300.000, sewa baru Rp1.400.000, dan refund `H53` Rp150.000 mengikuti keputusan sebelumnya. Potongan Rp50.000 diperlakukan sebagai air Rp10.000 sesuai `N53` dan potongan lain Rp40.000 tanpa rincian. |
| `Sept '24` 57 | Deposit Rp100.000 di `W57` diasumsikan termasuk di `G57`. Sisa Rp1.400.000 dicatat sebagai satu penerimaan sewa September untuk D7, mengikuti `F57`. Refund Rp196.000 tetap tercatat setelah potongan air Rp4.000. |
| `Dec '24` 85 | Sewa Rp1.400.000 dan deposit Rp200.000 sesuai komentar `V85`. `H85` Rp186.000 diasumsikan sebagai refund. Dari potongan Rp14.000, air diperkirakan Rp3.500 sesuai `Plan` dan Rp10.500 dicatat sebagai potongan lain tanpa rincian. |
| `Jan '25` 41 | Sewa Rp1.300.000 dan asumsi deposit Rp200.000 sesuai `W41`. `O41` menyebut potong deposit dan `M41` memuat perkiraan air Rp7.500. Kolom `Act` dan `KREDIT` kosong, sehingga nominal Rp7.500 hanya dicatat sebagai perkiraan. |
| `Feb '25` 63 | Sewa C14 Rp1.600.000. `H63` Rp185.000 tetap diasumsikan sebagai refund C12 sesuai `J63`. Selisih Rp15.000 dicatat sebagai potongan tanpa rincian. |
| `Feb '25` 66 | Sewa Rp1.500.000 dan asumsi deposit Rp200.000 sesuai komentar `U66`. Air Rp19.000 tercatat sebagai `Plan`, `Act` bernilai nol, dan `KREDIT` kosong. Potongan aktual belum tercatat. |
| `Mar '25` 24 | Sewa diasumsikan Rp1.300.000, terdiri dari Rp650.000 untuk setengah bulan dan Rp650.000 dari komponen Rp800.011. DP Rp700.000 sesuai `J24` dan sisa Rp150.011 disimpan di luar rekap sewa. Refund `H24` Rp180.000 tetap dicatat terpisah. |
| `Apr '25` 24 | `G24` diasumsikan mencakup deposit Rp200.000 yang juga dicatat di `H24`. Deposit dihitung sekali. Sewa Rp1.300.000 dan refund `I24` Rp190.000 dicatat terpisah. |
| `Apr '25` 56 | `G56` diasumsikan mencakup deposit Rp200.000 yang juga dicatat di `H56`. Deposit dihitung sekali. Sewa C6 Rp1.500.000 dicatat ke April. Catatan “gabung D14” disimpan tanpa mengalokasikan pembayaran ke D14. |

Pemrosesan ulang mengubah delapan status menjadi `lunas` berdasarkan asumsi kerja dan mengurangi penerimaan sewa Rp2.150.011. Jumlah penerimaan tetap 1.538. Daftar khusus 24 debit gabungan sudah selesai ditinjau untuk cleaning internal.

### Sewa dan refund Juli di luar 24 debit gabungan

Kredit Rp200.000 di `Jul '24` baris 32 (`H32`) dicatat sebagai refund deposit penghuni A9 yang masuk 6 Mei. `J32` mencatat “Refound Deposit” untuk penghuni yang sama dengan tab Mei dan Juni. Nominalnya cocok dengan `V32` Mei, dan komentar `V32` Juli mengulang tanggal masuk tersebut. Tanggal refund belum tercatat di `T32`.

Debit `G32` Rp1.400.000 semula ditahan karena catatan deposit di `J32`. Selisih dari `Harga` Rp1.200.000 sama dengan deposit Rp200.000 di `W32`. Komentar `W32` cocok dengan riwayat penghuni baru yang masuk 6 Juli. Tab Agustus dan September mengulang catatan deposit tersebut dengan debit masing-masing sebesar `Harga`. Setelah diproses ulang, sewa Juli masuk sebagai penerimaan Rp1.200.000 pada 4 Juli sesuai `B32`, dengan status `lunas`. Deposit `W32` dan refund `H32` dicatat terpisah dari sewa.

## Tindak lanjut 122 baris dari daftar cek privat

Saya terapkan 122 baris sumber yang bukti alokasinya cukup dari `data/interim/cek_status_pembayaran_315.csv`. Daftar cek mencatat nominal hasil cleaning dan status `sudah_diterapkan` per baris.

| Bukti | Baris sumber | Perubahan pada penerimaan sewa |
| --- | ---: | --- |
| Metode pembayaran kamar QRIS dan selisih yang cocok dengan kode kamar atau rumus debit | 97 | Pisahkan Rp9.180 kode unik. Porsi sewa per baris sesuai `Harga`. |
| Catatan deposit menyebut nominal atau tanggal masuk yang cocok dengan debit | 19 | Pisahkan Rp200.000 per baris, total Rp3.800.000. Porsi sewa per baris sesuai `Harga`. |
| Tiga pasangan pembayaran lintas bulan | 6 | Alokasikan pembayaran ke empat tagihan. Pisahkan deposit Rp200.000 pada C13. |

Pada C13, `Nov '24` dan `Dec '24` baris 62 dirujuk silang oleh `J62`. DP Rp700.000 dan porsi sewa Desember Rp800.000 melunasi tagihan Desember Rp1.500.000. Selisih Rp200.000 pada pembayaran Desember cocok dengan deposit di `R62–S62`.

Pada C17, `Dec '24` dan `Jan '25` baris 66 mencatat pembayaran Rp1.300.000 pada 29 Desember dan pelunasan Rp200.000 pada 2 Januari untuk satu tagihan Desember Rp1.500.000.

Pada D6, `J83` di `Dec '24` dan `Jan '25` mengaitkan saldo lebih Desember dengan tagihan Januari. Pembayaran Rp1.350.000 pada 22 Desember menjadi dua alokasi pada tanggal bayar yang sama, Rp1.300.000 untuk Desember dan Rp50.000 untuk Januari. Rp50.000 tersebut melengkapi pembayaran Rp1.250.000 pada 22 Januari. Nominal tagihan ditulis sekali per `id_tagihan`.

Total penerimaan sewa turun Rp4.009.180. Sebanyak 122 baris sumber yang semula `tidak_diketahui` menghasilkan 123 alokasi berstatus `lunas`. Jumlah alokasi naik dari 1.538 menjadi 1.539 karena satu pembayaran D6 dibagi ke dua tagihan. Pada tahap ini tersisa 193 baris `tidak_diketahui`, terdiri dari 75 kandidat yang perlu dicek dan 118 yang butuh bukti tambahan.

## Cek 19 kandidat kode unik QRIS

Semua sel debit di kolom `G` pada 19 baris berisi angka tetap. Saya hitung selisih `G − F` dan cek metode sewa, catatan air, dan deposit di baris sumber serta tab pembanding. Untuk delapan baris di `Mar '25`, tab pembanding mencatat QRIS untuk sewa penghuni yang sama dengan `Harga` dan debit yang sama. Saya pisahkan selisih kecilnya sebagai kode unik berdasarkan pola tersebut.

| Baris `Mar '25` | Kamar | Kode unik | Pembanding di `SRC-001` |
| ---: | --- | ---: | --- |
| 30 | A7 | Rp71 | `Apr '25` baris 30 dan `May '25` baris 63 |
| 35 | A12 | Rp121 | `Apr '25` baris 35 dan `May '25` baris 68 |
| 44 | A21 | Rp211 | `Jun '25` baris 77. Metode QRIS juga tercatat pada April dan Mei. |
| 57 | C7 | Rp73 | `Apr '25` baris 57 dan `May '25` baris 90 |
| 59 | C10 | Rp103 | `Apr '25` baris 59 dan `May '25` baris 92 |
| 67 | C18 | Rp183 | `Apr '25` baris 67, dengan tanggal bayar sama-sama tanggal 28. |
| 79 | D2 | Rp24 | `Apr '25` baris 79 dan `May '25` baris 112 |
| 83 | D6 | Rp64 | `May '25` dan `Jun '25` baris 116 |

Sebelas baris tetap `tidak_diketahui`. Lokasi sel dan alasan per baris ada di daftar cek privat.

| Kamar | Baris yang masih terbuka | Temuan |
| --- | --- | --- |
| A2 | Mar 25, May 58, Jun 58, Jul (2) 66, Aug 66 | Selisih Rp21 muncul pada sewa dengan metode BCA maupun QRIS. Di Juni dan Juli, metode QRIS pada baris sumber tercatat di bagian air. |
| A10 | Mar 33 | Pembanding QRIS Rp101 punya rincian penghuni dan siklus tanggal bayar yang berbeda. |
| D12 | Mar 89 dan Apr 89 | Sewa April tercatat BCA. Sewa Mei tercatat QRIS dengan selisih Rp124 yang sama. |
| D5 | May 115, Aug 123, Sept 123 | Ketiga baris mencatat BCA untuk sewa. Sewa Juli tercatat QRIS dengan selisih Rp54 yang sama. |

Porsi sewa pada delapan baris turun total Rp850 dan semuanya menjadi `lunas`. Jumlah penerimaan tetap 1.539 baris. Pada tahap ini ada 1.354 baris `lunas` dan 185 baris `tidak_diketahui`. Dari 185 baris itu, 67 masih kandidat tinjauan dan 118 masih butuh bukti tambahan.

## Cek periode tagihan untuk 50 pembayaran lintas bulan

Saya cocokkan kamar, rincian penghuni, `DD`, `Harga`, tanggal bayar, dan catatan di tab sekitar. Pada 44 baris, bukti mendukung tagihan bulan lembar dan tidak ada pencatatan pembayaran sewa yang sama di tab pembanding. Dari 44 baris itu, 40 dibayar sebelum bulan tagihan dan empat dibayar pada awal bulan berikutnya. Misalnya, A2 di `Aug'22` baris 25 dibayar pada 31 Juli untuk tagihan Agustus dengan `DD` tanggal 1. Tab Juli sudah mencatat pembayaran Juli pada tanggal 1.

| Baris yang tertunda pada cek awal | Temuan |
| --- | --- |
| `Dec'21` A25 | Pembayaran 30 November. Tab bulanan November 2021 belum tersedia untuk membandingkan tagihan kamar. |
| `Jan'22` A39 | Rincian penghuni berbeda di Desember, Januari, dan Februari. Tagihan Desember juga punya debit yang berbeda dari `Harga`. |
| `Nov'22` A29 | Pembayaran tercatat 1 Desember. Tab Desember mencatat perubahan jatuh tempo dari tanggal 30 ke 1, dengan debit kosong. Peruntukan pembayaran masih perlu dipastikan. |
| `Feb'23` A53 dan A60 | Tab Januari mencatat 31 Desember **2023** pada kedua kamar. Debit Maret tercatat tanpa tanggal. Urutan pembayaran belum bisa dipastikan. |
| `Apr'23` A59 | Keterangan pada tab Mei mengaitkan pembayaran April dengan potongan Rp1.400.000 di Mei. Alokasi antarbulan masih perlu dipastikan. |

Pada 44 baris yang diterapkan, `periode_tagihan`, `nominal_tagihan`, `tanggal_jatuh_tempo`, dan `id_tagihan` terisi, lalu status berubah menjadi `lunas`. Tanggal bayar, nominal pembayaran, dan total penerimaan sama dengan hasil sebelumnya. Pada tahap ini, 1.398 dari 1.539 baris berstatus `lunas` dan 141 masih `tidak_diketahui`. Rujukan sel dan alasan untuk semua 50 baris ada di daftar cek privat.

## Deposit D8 di Mei 2025

Di `SRC-001` tab `May '25` baris 118, debit Rp1.600.000 di `G118` melebihi `Harga` di `F118` sebesar Rp200.000. Selisihnya sama dengan `DEBET DEPOSIT` di `H118` dan nominal di riwayat deposit `U118`. `G118` berisi angka tetap dan `K118` kosong. Tab `Jun '25` mencatat deposit D8 Rp200.000 di `T118` dengan tanggal masuk 7 Mei di `U118`, sama dengan tanggal bayar di `B118` Mei. Pembayaran air di Mei tercatat Rp28.000 pada 1 Mei.

Setelah Rp200.000 dipisahkan sebagai deposit, penerimaan sewa D8 pada baris ini turun dari Rp1.600.000 menjadi Rp1.400.000 dan statusnya berubah menjadi `lunas`. Rujukan dan keputusan dicatat di daftar cek privat.

## Cek ulang 16 kandidat kode unik

Di `Mar '25` baris 45, debit A22 sebesar Rp1.300.221 melebihi `Harga` Rp1.300.000 sebesar Rp221. Metode bayar Maret tidak tercatat. Catatan `K33` di `Apr '25` menyebut penghuni pindah dari A22 ke A10. Sewa penghuni yang sama di A10 tercatat dibayar via QRIS pada April, Mei, dan Juni, masing-masing dengan selisih Rp101 dari harga yang sama. Saya pisahkan Rp221 karena selisihnya mengikuti kode kamar sebelum dan sesudah pindah. Sewa Maret menjadi Rp1.300.000 dengan status `lunas`.

Sebanyak 15 kandidat tetap terbuka. Delapan baris mencatat BCA untuk sewa tanpa keterangan fungsi selisihnya. Tujuh baris lain belum punya metode bayar sewa yang bisa dipastikan. Di beberapa baris, QRIS hanya tercatat untuk air, atau selisihnya cocok dengan pembanding dari penghuni berbeda. Sel debit pada seluruh kandidat berisi angka tetap. Rujukan sel dan keputusan per baris ada di daftar cek privat.

## Cek ulang enam periode tagihan

Di `Feb'23`, pembayaran D3 Rp900.000 pada 28 Januari (baris 53) dan D10 Rp1.300.000 pada 31 Januari (baris 60) masing-masing sama dengan `Harga`. Keduanya punya `DD` tanggal 1, dengan penghuni dan nominal yang sama di tab Januari–April. D3 kembali tercatat membayar tanggal 1 pada April–Agustus. D10 juga beberapa kali tercatat membayar menjelang awal bulan. Saya masukkan kedua pembayaran ke tagihan Februari 2023, jatuh tempo 1 Februari.

Tidak ditemukan pembayaran lain dengan tanggal dan nominal yang sama untuk kedua kamar. Tab Maret tidak mencatat tanggal bayar pada seluruh 34 baris kamar yang punya debit, termasuk D3 dan D10. Tanggal 31 Desember 2023 di `O26` dan `O33` pada tab Januari tetap perlu diperiksa tersendiri. Kedua tagihan Februari menjadi `lunas` dengan tanggal dan nominal pembayaran asli.

| Baris yang masih terbuka | Temuan |
| --- | --- |
| `Dec'21` A25 | A2 punya pola bayar menjelang awal bulan di tab 2022, tetapi lembar pendukung November 2021 tidak memuat register sewa untuk mengecek pembayaran 30 November. |
| `Jan'22` A39 | A15 berganti rincian penghuni di tab sekitar. Catatan Desember belum mengaitkan pembayaran 29 Desember dengan salah satu tagihan. |
| `Nov'22` A29 | Desember mencatat perubahan jatuh tempo ke tanggal 1 dan Januari punya pembayaran pada 1 Januari. Pembayaran 1 Desember masih bisa merujuk November atau Desember. |
| `Apr'23` A59 | D9 punya debit Rp1.400.000 pada 2 dan 31 Mei. Catatan pada tab Mei menyebut pembayaran April dan potongan di bulan Mei, sehingga kedua pencatatan belum bisa dipastikan terpisah. |

## Tinjauan 118 baris yang butuh bukti tambahan

Saya cek catatan, komentar sel, rumus debit, riwayat kamar, dan pembayaran di tab sekitar. Daftar cek privat memuat rujukan Excel dan usulan per baris. Pada tahap tinjauan ini, 40 baris ditandai `bisa_diselesaikan`.

| Penyebab utama | Ditinjau | Bisa diselesaikan dari Excel | Masih butuh bukti |
| --- | ---: | ---: | ---: |
| Debit lebih Rp200.000 | 43 | 15 | 28 |
| Kelebihan debit lainnya | 16 | 2 | 14 |
| Selisih kecil di luar pola kode | 6 | 1 | 5 |
| Debit di bawah `Harga` | 20 | 11 | 9 |
| Periode tagihan belum pasti | 33 | 11 | 22 |
| **Total** | **118** | **40** | **78** |

Contohnya, `Dec'21` A34 dan `Jan'22` A35 mencatat tarif non-AC Rp800.000 untuk penghuni yang sama. `Oct'22` A38 mencatat tambahan sewa kasur Rp100.000. `Jun '25` A62 memuat deposit Rp200.000 dengan tanggal masuk yang sama dengan tanggal bayar. Untuk D14, catatan Oktober dan November 2025 saling merujuk. Porsi sewa Rp500.000 dari Oktober dan Rp900.000 dari November cocok dengan satu tagihan November Rp1.400.000.

Kasus yang masih terbuka antara lain deposit lama yang muncul lagi di kolom kanan, tanggal yang bertentangan dengan bulan lembar, dan DP yang dirujuk ulang tanpa rincian penyelesaian. Sebanyak 19 kandidat dari tinjauan sebelumnya berada di luar pemeriksaan ini.

## Penerapan 40 baris dari daftar cek privat

| Hasil | Sebelum | Sesudah |
| --- | ---: | ---: |
| Alokasi dari 40 baris sumber | 40 | 42 |
| Alokasi kelompok ini yang berstatus `lunas` | 0 | 42 |
| Penerimaan sewa kelompok ini | Rp46.100.257 | Rp41.900.000 |
| Penerimaan sewa seluruh CSV | Rp1.844.713.665 | Rp1.840.513.408 |

Selisih penerimaan sewa Rp4.200.257 terdiri dari deposit Rp4.100.000, sewa kasur Rp100.000, dan kode unik QRIS Rp257. Tarif non-AC dan perpanjangan yang didukung catatan dipakai sebagai nominal tagihan. Rincian perubahan nominal, periode, dan status per baris ada di daftar cek privat.

- A9 di `Feb'23` baris 32 mencatat satu pembayaran Rp1.000.000 pada 21 Februari. Nilai itu dialokasikan ke sewa Rp800.000 dan perpanjangan satu minggu Rp200.000.
- D2 di `May '24` baris 52 mencatat dua pembayaran Rp500.000. Pembayaran 21 Mei untuk perpanjangan sampai 31 Mei. Pembayaran 30 Mei untuk perpanjangan sampai 10 Juni. Total dari baris ini tetap Rp1.000.000.
- D14 membayar Rp700.000 pada 17 Oktober 2025 dan Rp900.000 pada 5 November. Setelah deposit Rp200.000 dipisah dari pembayaran Oktober, kedua porsi sewa melunasi satu tagihan November Rp1.400.000. Nominal tagihan disimpan sekali pada ID tagihan yang sama.

Hasil perbandingan CSV mencakup 40 baris sumber yang berubah. Setiap debit di kelompok ini cocok dengan jumlah alokasi sewa dan komponen yang dipisahkan. Tidak ada pembayaran dari baris sumber lain dengan kamar dan tanggal bayar yang sama di CSV. Sebanyak 78 baris tetap butuh bukti tambahan dan 19 kandidat tinjauan sebelumnya juga tetap terbuka.

## Klarifikasi pemilik tentang pelunasan dan komponen debit

Pemilik mengonfirmasi lewat WhatsApp pada 2 Desember 2026 bahwa semua tagihan yang tercatat di `pembukuan 2025 -2026.xlsx` dan `Pembukuan BL-2025 R1.xlsx` sudah lunas. Pemilik menjelaskan bahwa sebagian penghuni membayar lewat jatuh tempo atau meminta tanggalnya dipindah.

- Denda bergantung pada jumlah hari keterlambatan. Pindah tanggal jatuh tempo juga bisa menambah biaya untuk hari tambahan. Petugas mencatat biaya tambahan ini secara manual.
- Deposit Rp200.000 dibayar saat pertama masuk. Biaya air terpisah dari `Harga` kamar dan dihitung dari selisih meter akhir dan awal dikalikan tarif per m³.

Di `SRC-002` tab `Sept'25` baris 95, `Harga` Rp1.500.000 dan debit Rp1.800.000. `J95` menyebut denda Rp300.000, tepat sebesar selisihnya. Untuk kasus lain, cocokkan nominal tambahan dengan catatan denda, riwayat masuk penghuni, atau bagian `AIR` sebelum memisahkannya dari sewa.

CSV 2021–2025 mencatat `status_pelunasan_pemilik = lunas` pada setiap baris dari kedua berkas. Pada 72 baris yang masih `perlu_verifikasi` saat konfirmasi dicatat, alokasi sewa kosong. Hasil tinjauan berikutnya ada di [cek ulang 72 baris](#cek-ulang-72-baris). Aturan pencocokan ada di [kamus data](data_dictionary.md#pencocokan-dan-keterbatasan-sumber).

### Pemisahan denda C4

C4 di `Sept'25` baris 95 sebelumnya ditahan karena `J95` menyebut denda. Setelah Rp300.000 dipisahkan dari debit Rp1.800.000, sewa September Rp1.500.000 masuk CSV sebagai `lunas`. Penerimaan sewa seluruh CSV bertambah Rp1.500.000 karena baris ini baru masuk. Pembayaran C4 pada tab Agustus dan Oktober tercatat pada tanggal lain.

`B95` berisi 9 September dan `E95` berisi `DD` tanggal 12, tetapi `J95` menyebut keterlambatan satu minggu. Tanggal bayar tetap 9 September. Jatuh tempo pada baris ini dikosongkan untuk cek ulang sebelum menghitung keterlambatan.

Pada 97 baris yang sudah berstatus `tidak_diketahui`, catatan, komentar sel, rumus, dan tab sekitar belum menunjukkan nominal denda yang bisa dipasangkan ke pembayaran yang sama. Ke-97 baris tetap terbuka.

### Cek biaya air pada 97 baris terbuka

Dari 97 baris yang berstatus `tidak_diketahui`, ada 67 dengan debit di atas `Harga`. Sebanyak 52 dari 67 baris itu punya `AIR Act` positif. Tidak ada yang nominal `Act` atau `Plan`-nya sama dengan selisih debit. Saya juga cek rumus debit, catatan, dan bacaan meter di sekitar periode pembayaran untuk mencari biaya air yang mungkin dicatat bersama sewa.

Lembar meter `SRC-002/20` menghitung volume dari selisih angka meter. Beberapa periode 2025 memakai tarif sekitar Rp3.003 per m³ dari `FF3`. Lembar `SRC-002/21` juga menunjukkan pembulatan biaya dan penambahan kode kamar pada nominal pembayaran air.

| Baris | Hasil cek |
| --- | --- |
| `Apr '25` baris 82, D5 | Volume 3,65 m³ pada `SRC-002/20` sel `HD53` menghasilkan Rp10.960,96 di `HE53`. Setelah dibulatkan ke Rp11.000 dan ditambah kode Rp54, hasilnya cocok dengan `AIR Act` Rp11.054 pada 2 April. Selisih debit sewa 8 April sebesar Rp6.554 masih belum terjelaskan. |
| `Jul '25 (2)` baris 104, C14 | Tanggal di bagian `AIR` sama dengan tanggal bayar sewa. `AIR Act` tercatat Rp17.643, sedangkan selisih debit sewa Rp314. |
| `Aug '25` baris 66, A2 | Selisih debit Rp21 sama dengan selisih `Act` Rp8.021 dan `Plan` Rp8.000. Rumus `S10` di `SRC-002/21` menunjukkan Rp21 ditambahkan sebagai kode kamar pada nominal air. Tanggal di bagian `AIR` adalah 2 Agustus dan tanggal bayar sewa 25 Agustus. |

Belum ada biaya air yang bisa dipisahkan dari debit sewa pada kelompok ini. Setelah diproses ulang, hasil CSV tetap 1.542 baris, termasuk 97 yang berstatus `tidak_diketahui`.

### Cek deposit pada 97 baris terbuka

Ada 29 baris dengan selisih `DEBIT` dan `Harga` tepat Rp200.000. Saya cocokkan kolom `DEPOSIT`, catatan penghuni baru, dan tanggal masuk dengan pembayaran serta tab sekitar. Satu baris menyebut deposit langsung di `KETERANGAN`. Empat baris lain memakai aturan deposit awal Rp200.000 dari pemilik, dengan catatan masuk dan sewa bulan berikutnya sebagai pembanding.

| Tab dan baris | Bukti Excel | Nominal sewa di CSV |
| --- | --- | ---: |
| `Sept'25` baris 72, A8 (`SRC-002/3`) | `J72` dan komentar `B72` mencatat penghuni baru. Tanggal masuk dan bayar sama-sama 11 September. `oct'25 new` baris 72 mencatat sewa penghuni yang sama Rp1.300.000. | Rp1.500.000 → Rp1.300.000 |
| `Sept'25` baris 100, C10 (`SRC-002/3`) | `J100` mencatat penghuni baru 11 September dan menulis deposit sebagai `deposti`. `B100` juga bertanggal 11 September. | Rp1.700.000 → Rp1.500.000 |
| `oct'25 new` baris 121, D3 (`SRC-002/4`) | `J121` mencatat masuk 3 Oktober, sama dengan tanggal bayar di `B121`. `Harga` bulan berikutnya tetap Rp1.400.000 di `SRC-002/5 F121`. Catatan denda pada lembar November merujuk pembayaran November. | Rp1.600.000 → Rp1.400.000 |
| `dec'25` baris 101, C11 (`SRC-002/6`) | `J101` mencatat masuk 7 Desember dan `B101` mencatat pembayaran di hari yang sama. Sewa penghuni yang sama pada Januari 2026 Rp1.500.000 di `SRC-002/7` baris 105. | Rp1.700.000 → Rp1.500.000 |
| `dec'25` baris 129, D11 (`SRC-002/6`) | `J129` mencatat masuk 15 Desember dan `B129` mencatat bayar 16 Desember. Sewa penghuni yang sama pada Januari 2026 Rp1.400.000 di `SRC-002/7` baris 133. | Rp1.600.000 → Rp1.400.000 |

Rp200.000 dipisahkan dari sewa pada masing-masing baris. Kelimanya menjadi `lunas` karena nilai sewa sama dengan `Harga`. Total penerimaan sewa turun Rp1.000.000, dari Rp1.842.013.408 menjadi Rp1.841.013.408. CSV tetap memuat 1.542 baris.

Saat itu 24 baris lain dengan selisih Rp200.000 masih terbuka. Dengan 68 baris lain, total status `tidak_diketahui` pada tahap tersebut 92.

### Tindak lanjut 24 selisih Rp200.000

Saya cek ulang daftar masuk, kolom `DEPOSIT`, komentar sel, dan catatan kas pada tab yang sama atau bulan sekitar. Delapan baris cocok dengan deposit awal dan satu dengan DP pemesanan yang batal.

| Tab dan baris | Bukti yang dipakai | Nominal sewa di CSV |
| --- | --- | ---: |
| `Feb'23` baris 29, A6 | Rumus `G29` memisahkan Rp200.000 dan Rp800.000. `J29` menyebut DP Rp200.000 untuk pemesanan yang batal. `F29` mencatat sewa Rp800.000. | Rp1.000.000 → Rp800.000 |
| `Dec '24` baris 91, D14 | Tab November mencatat penghuni lama keluar dan refund Rp193.500 di `H91`. `J91` Desember mencatat penghuni baru, dengan pembayaran pertama 4 Desember dan sewa berikutnya Rp1.400.000 di `Jan '25` baris 91. Komentar `V91` Desember berasal dari deposit Oktober. | Rp1.600.000 → Rp1.400.000 |
| `Jun '25` baris 114, D4 | Bagian `DEPOSIT` mencatat Rp200.000 di `T114` dan riwayat masuk 2 Juni di `V114`, sama dengan tanggal bayar. Tab Mei mencatat refund Rp200.000 di `I114` untuk penghuni sebelumnya. | Rp1.600.000 → Rp1.400.000 |
| `Jul '25 (2)` baris 72, A8 | Tiga versi Juli mencatat penghuni baru pada pembayaran tunai 8 Juli. Pada tanggal yang sama, catatan kas baris 183 memuat refund A8 Rp190.000. Tab Agustus baris 99 mencatat penghuni Juli pindah dari A8 ke C8. | Rp1.500.000 → Rp1.300.000 |
| `Aug '25` baris 94, C3 | Tab `Jul '25 (2)` baris 184 mencatat refund C3 Rp150.000. `J94` Agustus dan komentar `D33` pada riwayat kamar `SRC-002/22` mencatat penghuni baru sebelum pembayaran 13 Agustus. Tanggal masuk tercatat 9 dan 12 Agustus pada kedua sumber. Penghuni yang sama membayar Rp1.500.000 pada 13 September. | Rp1.700.000 → Rp1.500.000 |
| `Sept'25` baris 124, D6 | `H173` mencatat refund D6 Rp140.000 pada 22 September. Pembayaran 27 September mendahului tanggal masuk 29 September di `J124`. Penghuni yang sama membayar Rp1.400.000 pada Oktober, baris 124. | Rp1.600.000 → Rp1.400.000 |
| `oct'25 new` baris 84, A20 | `B84` dan `J84` menempatkan pembayaran dan masuk penghuni baru pada 18 Oktober. `H186` mencatat refund A20 Rp190.000 pada 20 Oktober. | Rp1.500.000 → Rp1.300.000 |
| `oct'25 new` baris 104, C14 | Refund C14 Rp145.000 tercatat 10 Oktober di `H172`. `J104` mencatat penghuni baru pada 20 Oktober dengan tahun tertulis `20`. `B104` bertanggal 20 Oktober 2025 dan tab November baris 104 mencatat penghuni yang sama membayar Rp1.500.000. | Rp1.700.000 → Rp1.500.000 |
| `oct'25 new` baris 134, D16 | Catatan kas `H173` mencatat refund D16 Rp190.000 pada 11 Oktober. `J134` mencatat penghuni baru masuk 16 Oktober, sama dengan tanggal bayar. Sewa November baris 134 Rp1.400.000. Komentar `G134` juga menyebut deposit dan DP Rp500.000. Nominal yang dipisahkan dari pembayaran Oktober mengikuti selisih Rp200.000. | Rp1.600.000 → Rp1.400.000 |

Kesembilan pembayaran menjadi `lunas` karena bagian sewanya sama dengan `Harga`. Total penerimaan sewa turun Rp1.800.000, dari Rp1.841.013.408 menjadi Rp1.839.213.408. Pemeriksaan CSV memastikan setiap pembayaran yang diubah hanya muncul sekali untuk kamar dan tanggal tersebut.

Sebanyak 15 dari 24 kasus tetap terbuka. Misalnya, riwayat D2 Oktober 2024 memuat tanggal deposit yang berbeda dengan catatan masuk. Refund D11 Oktober 2024, A10 Januari 2025, C11 Maret 2025, dan beberapa catatan kas lain bisa dicatat terpisah. Selisih debit sewanya masih perlu bukti. Rujukan dan hasil cek tiap baris ada di daftar cek privat. Ada 83 baris berstatus `tidak_diketahui` setelah pengolahan ulang.

### Cek denda pada 15 selisih Rp200.000

Saya cocokkan `DATE`, `DD`, rumus `DEBIT`, dan catatan denda pada lembar yang sama serta tab sekitar. Sebelas pembayaran tercatat tepat pada `DD`, dua lebih awal menurut kolom `DATE`, satu lewat `DD`, dan satu punya tanggal gabungan yang bertentangan dengan catatan.

| Tab dan baris | Hasil cek |
| --- | --- |
| `oct'25 new` baris 101, C11 | `B101` mencatat bayar 13 Oktober, tujuh hari setelah `DD` tanggal 6. `J101` mencatat penghuni baru masuk 13 Oktober. `G101` berisi Rp1.700.000 tanpa rumus atau rincian denda. Catatan kas baris 174 mencatat refund C11 Rp200.000 pada 12 Oktober sebagai transaksi terpisah. |
| `Oct'22` baris 24, A1 | `G24` menjumlahkan Rp200.000, Rp300.000, dan Rp500.000. Tanggal bayar sama dengan `DD` tanggal 30. `J24` menyebut perpanjangan tanggal 25–30 tanpa rincian alokasi Rp200.000. |
| `Oct '24` baris 52, D2 | `B52` menempatkan dua tanggal di September. `J52` menyebut 26 September dan 3 Oktober, sementara `DD` tercatat tanggal 3. Rumus `G52` berisi Rp500.000 dan Rp1.100.000 tanpa komponen denda terpisah. |
| `oct'25 new` baris 128, D10 | `B128` mencatat 3 Oktober, sebelum `DD` tanggal 10. `J128` menyebut DP 3 September dan masuk 25 Oktober. Rumus `G128` berisi Rp500.000 dan Rp1.100.000. Catatan denda di `nov'25 J128` merujuk transaksi November. |
| `Jun '25` baris 100, C18 | Bayar tepat pada `DD` 30 Juni. Catatan denda C18 di `Sept'25 J108` menyebut sisa pembayaran Agustus. |

Catatan pembanding untuk keterlambatan satu minggu memuat nominal berbeda, yaitu Rp100.000 di `Aug '25 J124` dan Rp300.000 di `Sept'25 J95`. Belum ada bukti yang mengaitkan Rp200.000 sebagai denda pada 15 pembayaran yang dicek. Rujukan per baris ditambahkan ke daftar cek privat.

Setelah CSV diproses ulang, 15 kasus tetap terbuka. Hasil keseluruhan tetap 1.542 baris, dengan 1.459 `lunas` dan 83 `tidak_diketahui`. Total sewa tetap Rp1.839.213.408.

### Cek deposit C11 Oktober 2025

| Tab, baris 101 | Penghuni dan `DD` | Pembayaran |
| --- | --- | --- |
| `Sept'25` | Penghuni lama, `E101` tanggal 13 | `B101` 14 September, `G101` Rp1.500.000 |
| `oct'25 new` | Penghuni baru masuk 13 Oktober menurut `J101`, `E101` tanggal 6 | `B101` 13 Oktober, `G101` Rp1.700.000 |
| `nov'25` | Penghuni sama dengan Oktober, `E101` tanggal 6 | `B101` 6 November, `G101` Rp1.500.000 |

Refund C11 Rp200.000 tercatat di kas pada 12 Oktober (`B174`, `C174`, `H174`). Besoknya penghuni baru masuk dan membayar Rp1.700.000. Dari catatan pergantian penghuni, pola sewa November, dan aturan deposit awal pemilik, Rp200.000 dipisahkan sebagai deposit. Sewa Oktober menjadi Rp1.500.000 dan statusnya `lunas`. Refund 12 Oktober dicatat terpisah di daftar cek privat.

Angka `DD` tanggal 6 cocok dengan jadwal penghuni baru pada November. Jatuh tempo pembayaran pertama pada Oktober belum bisa dipastikan karena tanggal 6 mendahului tanggal masuk. Saya kosongkan `tanggal_jatuh_tempo` Oktober di CSV dan tandai untuk cek ulang.

Total sewa setelah proses ulang menjadi Rp1.839.013.408. Masih ada 14 kasus dengan selisih Rp200.000 yang terbuka, dari total 82 baris `tidak_diketahui`.

### Cek deposit D2 Oktober 2024

Di `Oct '24` baris 52, rumus `G52` menjumlahkan Rp500.000 dan Rp1.100.000. Selisih totalnya dari `Harga` Rp1.400.000 sama dengan deposit Rp200.000 di `X52`. Komentar `X52` mengaitkan deposit dengan penghuni Oktober. Tab `Sept '24` baris 52 mencatat kamar kosong, kredit refund Rp200.000, dan debit kosong. Riwayat kamar pada `SRC-001/51 E59` mencatat masuk 3 Oktober. Tab `Nov '24` baris 79 mengulang nilai dan komentar deposit yang sama untuk penghuni tersebut, dengan debit sebesar sewa Rp1.400.000.

`B52` tertulis `26 + 3/09/2024`. `J52` menyebut 26 September dan 3 Oktober, sementara komentar `X52` menuliskan tanggal deposit 3 September. Tanggal masuk 3 Oktober cocok dengan riwayat kamar. Tanggal pembayaran yang berselisih dan pembagian nominal per tanggal masih perlu dipastikan. CSV menyimpan tanggal gabungan sesuai `B52`, dan nominalnya dihitung sekali untuk tagihan Oktober.

Setelah deposit dipisahkan, sewa D2 Oktober turun dari Rp1.600.000 menjadi Rp1.400.000 dan statusnya `lunas`. Total sewa menjadi Rp1.838.813.408. Masih ada 13 kasus dengan selisih Rp200.000 yang terbuka, dari total 81 baris `tidak_diketahui`.

### Alokasi perpanjangan A1 Oktober 2022

Di `Oct'22` baris 24, `J24` mencatat perpanjangan 25–30 Oktober dan rumus `G24` menjumlahkan Rp200.000, Rp300.000, dan Rp500.000. Penghuni yang sama di `Nov'22` baris 24 punya `Harga` Rp800.000 dan `DEBIT` nol. `J24` November mencatat pembayaran di muka pada Oktober, dengan tanggal 30 Oktober di `B24`. Desember mencatat pembayaran Rp800.000 tersendiri untuk penghuni tersebut.

Saya alokasikan Rp200.000 untuk perpanjangan Oktober dan Rp800.000 dari dua komponen lain di rumus untuk sewa November. Kedua tagihan berstatus `lunas` dengan tanggal bayar 30 Oktober 2022. Jatuh tempo perpanjangan 30 Oktober dan jatuh tempo sewa November 5 November mengikuti `DD` di masing-masing tab.

Satu debit sumber Rp1.000.000 sekarang tercatat sebagai dua alokasi dengan total yang sama. Total penerimaan sewa seluruh CSV tetap Rp1.838.813.408. Masih ada 12 kasus dengan selisih Rp200.000 yang terbuka, dari total 80 baris `tidak_diketahui`.

### Cek deposit A12 Desember 2023

Rincian A12 di baris 35 menunjukkan penghuni berbeda pada November, Desember, dan Januari. Ketiga pembayaran masing-masing Rp1.400.000 dengan `Harga` Rp1.200.000. Deposit Rp200.000 tertulis di `H35` November dan `J35` Januari. Riwayat kamar di `SRC-001/51 B15` mencatat penghuni berikutnya masuk 20 Januari. Pada Februari, penghuni tersebut membayar Rp1.200.000, sama dengan `Harga`.

`J35` Desember hanya mencatat uang tunai. Saya pakai pola pergantian penghuni dan setoran awal di kedua tab pembanding untuk memisahkan Rp200.000 sebagai deposit dari pembayaran 17 Desember. Catatan refund baris 88 Desember dan Januari sama-sama mencantumkan A12 dalam kelompok beberapa kamar. Catatan tersebut belum menunjukkan tanggal atau penerima refund A12 secara per transaksi.

Setelah proses ulang, sewa Desember Rp1.200.000 berstatus `lunas`. Total penerimaan sewa menjadi Rp1.838.613.408. Masih ada 11 kasus dengan selisih Rp200.000 yang terbuka, dari total 79 baris `tidak_diketahui`.

### Cek deposit A11 Juli 2024

Di `Jul '24` baris 34, komentar pada `V34` bertanggal 30 Juli, sama dengan pembayaran di `B34`. Ejaan namanya berbeda satu huruf terakhir dari rincian penghuni Juli di `C34`. Dengan tanggal yang sama dan nominal `V34` Rp200.000 yang tepat sebesar selisih `G34` dan `F34`, saya kaitkan catatan itu dengan deposit pembayaran Juli. `R34–S34` mencatat deposit lama bertanggal 18 Maret.

`J34` Juli bertuliskan `New Price`. `Harga` naik dari Rp1.200.000 pada Juni menjadi Rp1.300.000 pada Juli dan tetap Rp1.300.000 pada Agustus. Baris Agustus menandai kamar kosong dan kolom debitnya kosong.

Setelah deposit Rp200.000 dipisahkan, sewa Juli tercatat Rp1.300.000 dan berstatus `lunas`. Total penerimaan sewa menjadi Rp1.838.413.408. Masih ada 10 kasus dengan selisih Rp200.000 yang terbuka, dari total 78 baris `tidak_diketahui`.

### Cek deposit dan refund D11 Oktober 2024

Komentar deposit Rp200.000 bertanggal 6 September di `V61` muncul kembali di `V61` Oktober dan `V88` November. Komentar itu merujuk penghuni September. Nama dalam catatan refund `J61` Oktober juga cocok dengan penghuni September, sehingga kredit `H61` Rp200.000 dicatat sebagai refund terpisah dari sewa. Refund Rp189.000 pada 2 September tercatat untuk penghuni sebelumnya.

Rincian penghuni pada pembayaran 12 Oktober berbeda dari September dan sama dengan `C88` November. Pada November, penghuni tersebut membayar Rp1.400.000 pada 12 November, sesuai `Harga`. Saya pisahkan selisih Rp200.000 di debit Oktober sebagai deposit awal penghuni pengganti berdasarkan pergantian penghuni, refund, dan pola pembayaran November.

Setelah proses ulang, sewa Oktober tercatat Rp1.400.000 dan berstatus `lunas`. Total penerimaan sewa menjadi Rp1.838.213.408. Masih ada sembilan kasus dengan selisih Rp200.000 yang terbuka, dari total 77 baris `tidak_diketahui`.

### Cek deposit D15 Oktober 2024

`J65` di `Oct '24` mencatat penghuni September pindah ke A4 pada 10 Oktober. Rinciannya cocok dengan `C27` A4, dan pembayaran A4 pada 28 Oktober tercatat Rp1.300.000 sesuai `Harga`. Penghuni pengganti D15 pertama kali tercatat membayar pada 12 Oktober, tepat pada `DD`, dengan debit Rp1.600.000. Pada 12 November, penghuni yang sama membayar Rp1.400.000 sesuai `Harga` di baris 92.

Entri Rp200.000 di `R65–S65` sudah tercatat pada September dan muncul ulang di November. Saya gunakan pergantian penghuni dan pola pembayaran untuk mengalokasikan selisih Rp200.000 pada debit 12 Oktober sebagai deposit awal penghuni pengganti.

Setelah proses ulang, sewa Oktober Rp1.400.000 berstatus `lunas`. Total penerimaan sewa menjadi Rp1.838.013.408. Masih ada delapan kasus dengan selisih Rp200.000 yang terbuka, dari total 76 baris `tidak_diketahui`.

### Cek deposit A8 November 2024

Komentar `F31` menyebut tambahan kasur Rp100.000. Rumus `F31` menjumlahkan Rp1.300.000 dan Rp100.000 menjadi `Harga` Rp1.400.000. Rumus dan nominal itu muncul lagi untuk penghuni yang sama di `Dec '24` baris 31, saat debitnya juga Rp1.400.000.

`J31` November menyebut pindah ke D2 pada tanggal 28. Rincian penghuni D2 di tab November dan Desember berbeda dari A8 November. Penghuni A8 Oktober cocok dengan C18 November, yang masih mencatat deposit lama bertanggal 28 Februari di `R67–S67`. Pada pembayaran A8 tanggal 22 November, rincian A8 menunjukkan penghuni pengganti. Salah satu unsur namanya juga muncul pada catatan refund Rp150.000 di `Jan '25 J31`.

Berdasarkan pergantian penghuni, harga Desember, dan catatan refund, saya pisahkan Rp200.000 sebagai deposit awal dari debit Rp1.600.000. Sewa A8 November tercatat Rp1.400.000 termasuk tambahan kasur dan berstatus `lunas`. Total penerimaan sewa setelah proses ulang menjadi Rp1.837.813.408. Masih ada tujuh kasus dengan selisih Rp200.000 yang terbuka, dari total 75 baris `tidak_diketahui`.

### Cek deposit A10 Januari 2025

Di `Jan '25` baris 33, nama pada catatan `J33` cocok dengan penghuni Desember. Kredit `H33` Rp181.000 dicatat sebagai refund penghuni tersebut di daftar cek privat. Rincian penghuni Januari berbeda dari Desember dan sama dengan Februari, saat debit dan `Harga` sama-sama Rp1.300.000.

`U33` berisi Rp200.000 di bagian `DATE OUT` dan komentarnya memuat tanggal 26 Januari serta satu unsur nama penghuni pengganti. Nominal itu sama dengan selisih debit Rp1.500.000 dan `Harga` Rp1.300.000 pada 24 Januari. Saya pisahkan selisihnya sebagai deposit awal berdasarkan pergantian penghuni, nominal, dan pembayaran Februari. Tanggal bayar sewa tetap 24 Januari sesuai `B33`. Tanggal 26 Januari dipertahankan sebagai rujukan komentar deposit.

Setelah proses ulang, sewa A10 Januari tercatat Rp1.300.000 dan berstatus `lunas`. Total penerimaan sewa menjadi Rp1.837.613.408. Masih ada enam kasus dengan selisih Rp200.000 yang terbuka, dari total 74 baris `tidak_diketahui`.

### Cek deposit dan refund C11 Maret 2025

`R60–S60` pada Februari dan Maret mencatat deposit Rp200.000 bertanggal 2 Januari. Nilai dan komentar yang sama muncul di `T60–U60` pada April. Nama dalam komentar cocok dengan penghuni Februari, begitu juga nama dalam catatan refund `J60` Maret. Kredit `H60` Rp187.500 sesuai deposit lama dikurangi Rp12.500 pada `AIR Plan` (`M60`), dengan catatan `Air Refund` di `O60`.

Rincian penghuni Maret berbeda dari Februari dan sama dengan April. Pada 2 Maret, penghuni pengganti membayar Rp1.700.000 tepat pada `DD`, dengan `Harga` Rp1.500.000. Pada 2 April, bagian sewa dari debit Rp1.500.113 adalah Rp1.500.000 setelah kode unik QRIS Rp113 dipisahkan. Pergantian penghuni, refund lama, dan pembayaran April mendukung pemisahan Rp200.000 sebagai deposit awal dari debit Maret.

Setelah proses ulang, sewa Maret tercatat Rp1.500.000 dan berstatus `lunas`. Refund Rp187.500 dicatat terpisah di daftar cek privat. Total penerimaan sewa menjadi Rp1.837.413.408. Masih ada lima kasus dengan selisih Rp200.000 yang terbuka, dari total 73 baris `tidak_diketahui`.

### Cek deposit dan refund C1 September 2025

Komentar `E31` di riwayat kamar (`SRC-002/22`) menyebut penghuni lama keluar 17 September. Sel `E31` bertanggal 18 September. Di `Sept'25` baris 92, `B92` mencatat pembayaran Rp1.700.000 pada 27 September. `J92` mencatat penghuni baru masuk 28 September, sama dengan hari jatuh tempo di `E92`.

Refund C1 Rp145.000 tercatat pada 2 Oktober di `oct'25 new` baris 168, bersama refund beberapa kamar dengan rujukan transfer yang sama. Nominal tersebut dicatat terpisah dari penerimaan sewa di daftar cek privat. Keterangan `Dep. 200` pada rincian C1 muncul di tab Agustus, September, dan Oktober.

Pembayaran menjelang tanggal masuk dan debit Oktober sebesar `Harga` Rp1.500.000 mendukung alokasi selisih September Rp200.000 sebagai deposit awal. Setelah proses ulang, sewa C1 September tercatat Rp1.500.000 dan berstatus `lunas`, dengan tanggal bayar 27 September. Total kolom `nominal_pembayaran` pada tahap ini Rp1.837.213.408. Masih ada empat kasus dengan selisih Rp200.000 yang terbuka, dari total 72 baris `tidak_diketahui`.

## Pemisahan debit asli dan alokasi sewa

Kolom `nominal_pembayaran` diganti karena masih menjumlahkan bagian sewa yang sudah cocok dan nominal yang belum selesai dicek. Angka berikut berasal dari pengolahan ulang 2021–2025 sebelum cek ulang 72 baris.

| Pemeriksaan | Hasil |
| --- | ---: |
| Jumlah kolom `nominal_pembayaran` sebelum dipisah | Rp1.837.213.408 |
| Jumlah `nominal_debit_asli` dari 1.537 baris sumber yang lolos | Rp1.855.574.177 |
| Jumlah `nominal_alokasi_sewa` pada 1.471 baris `teralokasi` | Rp1.745.400.000 |
| Debit asli dari 72 baris `perlu_verifikasi` dengan alokasi sewa kosong | Rp91.813.408 |
| Bagian debit dari sumber yang sudah dialokasikan dan dikeluarkan dari sewa sesuai keputusan cleaning | Rp18.360.769 |

Debit asli dicocokkan kembali ke Excel. Enam debit sumber menghasilkan lebih dari satu baris pembayaran. Nilai debit ditulis sekali per baris sumber agar penjumlahannya aman. Nominal sewa pada baris yang sudah cocok, nominal dan ID tagihan, tanggal, status pembayaran, serta daftar cek privat sama dengan hasil sebelumnya. Untuk dashboard penerimaan sewa, pakai `nominal_alokasi_sewa`. Rincian pemakaian ada di [kamus data](data_dictionary.md).

## Cek ulang 72 baris

Saya cocokkan `DEBIT` dan `Harga` dengan `DATE`, `DD`, rumus, komentar sel, `KETERANGAN`, `AIR`, riwayat `DEPOSIT`, dan tab sekitar. Sembilan baris sumber punya bukti yang cukup.

| Tab dan baris | Dasar perubahan | Alokasi sewa |
| --- | --- | ---: |
| `Jul'22` 26 · A3 | `G26` memisah Rp295.000 dari sewa. `J26` mencatat pindah jatuh tempo dari tanggal 15 ke 25. `DD` Agustus tetap 25. | Rp800.000 |
| `Apr'23` 35 · A12 | `J35` mencatat tarif non-AC karena AC rusak. Debit Rp800.000 cocok dengan tarif non-AC yang tercatat di pembukuan. | Rp800.000 |
| `Jun'23` 33 · A10 | `J33` menyebut bayar 1,5 bulan saat menggeser jatuh tempo ke tanggal 25. Rp600.000 dipakai sebagai sewa setengah bulan tambahan. Jatuh tempo untuk bagian tambahan kosong. | Rp1.800.000 |
| `Jun'23` 37 · A14 | `J37` mencatat pindah jatuh tempo 21 ke 28, sesuai perubahan `DD` dari Mei. Sisihkan Rp300.000. | Rp1.200.000 |
| `Jul '23` 37 · A14 | `J37` menyebut tambahan Rp300.000 untuk pindah tujuh hari dari tanggal 28. Tab Agustus merujuk biaya itu dan memakai `DD` tanggal 4. Bayar 1 Agustus untuk tagihan Juli yang jatuh tempo 4 Agustus. | Rp1.200.000 |
| `Mar '24` 26 · A3 | `S26` bertambah dari Rp100.000 pada Februari menjadi Rp200.000 dengan rumus dua setoran. `R26` menambah tanggal 27 Maret. Pisahkan cicilan deposit Rp100.000. | Rp1.200.000 |
| `Mar '24` 59 · D9 | Tab Januari menyebut deposit belum dibayar. Februari mencatat Rp100.000 dan `S59` Maret menambah Rp100.000. Catatan tanggal di `R59` Maret memuat hari 15, sesuai `B59`. Pisahkan cicilan deposit Rp100.000. | Rp1.400.000 |
| `Aug '24` 65 · D15 | `G65` memisah Rp260.000 dari sewa. `J65` mencatat pindah tanggal 22 ke 28, sesuai `DD` September. | Rp1.300.000 |
| `nov'25` 84 · A20 | Penghuni baru masuk dan bayar pada 17 November. `H173` mencatat refund penghuni sebelumnya setelah potongan air. Pisahkan deposit awal Rp200.000 dari debit penghuni baru. | Rp1.300.000 |

Sembilan baris sumber menghasilkan 10 alokasi `lunas`. Satu debit A10 dipecah ke dua bagian sewa dan debit aslinya tercatat sekali. Alokasi sewa bertambah Rp11.000.000 menjadi **Rp1.756.400.000**. Sembilan alokasi punya tanggal bayar dan jatuh tempo untuk KPI ketepatan waktu. Total debit asli dari 1.537 baris sumber tetap Rp1.855.574.177 dan cocok dengan Excel.

Pada tahap ini **63 baris** masih perlu verifikasi. Pada 34 baris debit melebihi `Harga`, 13 baris di bawah `Harga`, dan 16 baris nilainya sama tapi periode atau pencocokannya belum jelas. Nominal `AIR Plan` dan `AIR Act` yang tersedia tidak cocok dengan selisih positif pada baris yang ditinjau. Catatan denda di tab pembanding perlu merujuk transaksi yang sama. Untuk C2 Oktober–November 2025, DP dan pembayaran lanjutan saling merujuk, sedangkan selisih gabungannya belum bisa dipastikan sebagai deposit dan ditelusuri ke salah satu pembayaran.

## Cek periode untuk 16 baris yang debitnya sama dengan Harga

Dua pembayaran bisa dihubungkan ke periode tagihan. Saya cek kamar, rincian penghuni, `DD`, nominal dan tanggal di tab sekitar, serta pencatatan debit lain untuk kamar dan tanggal yang sama.

| Baris | Tanggal bayar | Tagihan dan jatuh tempo | Alasan |
| --- | --- | --- | --- |
| `Jan'22` A39 · A15 | 29 Desember 2021 | Januari 2022, 1 Januari | Bayar tiga hari sebelum `DD`. Baris Desember mencatat penghuni lain dan tarif non-AC dengan debit Rp800.000 pada 27 November. Februari sudah punya pembayaran terpisah. Alokasikan Rp1.200.000 ke Januari. |
| `Apr'23` A59 · D9 | 2 Mei 2023 | April 2023, 30 April | Pembayaran dua hari setelah `DD`. `May'23 J59` menyebut pembayaran April Rp1.400.000 terkait potongan di Mei. Pakai debit pada baris April untuk tagihan April. Tahan debit pada baris Mei karena belum jelas apakah transaksi sewa yang terpisah. |

| Baris yang masih terbuka | Alasan |
| --- | --- |
| `Dec'21` A25 | Tanggal 30 November dekat dengan `DD` 4 Desember. Register sewa November belum tersedia untuk memastikan alokasi dan memeriksa pembayaran lain. |
| `Nov'22` A29 | Pembayaran 1 Desember cocok dengan perubahan `DD` di tab Desember dan juga dekat dengan jatuh tempo November. Debit di tab Desember kosong. |
| `Jan'23` N26, N33 | Keduanya bertanggal 31 Desember 2023. Tab Februari punya pembayaran tersendiri dan tab Maret memuat debit tanpa tanggal. |
| `May'23` A59 | `J59` merujuk potongan pembayaran April. Debit 31 Mei perlu bukti transaksi tersendiri. |
| `Jun'23` A42 dan `Feb '25` A91 | Keduanya bertanggal Januari, jauh dari bulan tagihan pada judul lembar. Tab sekitar belum memberi rujukan pembayaran yang cukup. |
| `Nov '23` A55 dan `Dec '23` A55 | Kedua baris D5 memuat nominal dan keterangan kas yang sama. Tanggal 1 Desember di baris November cocok dengan `DD` Desember, sedangkan baris Desember bertanggal 1 Desember 2024. |
| `Dec '23` A34, A54 | Tanggal bayar tertulis Desember 2024. Tab sekitar mendukung pola bulanan, tetapi belum memberi bukti tanggal untuk kedua debit ini. |
| `Jun '24` A44, A55 dan `Aug '24` A55 | Tanggal di baris Juni jatuh pada Juli. Tab Juli juga mencatat A21 dan D5. Untuk D5, debit pada baris Agustus jatuh pada salah satu tanggal pembayaran gabungan di tab Juli. |

Alokasi sewa naik Rp2.600.000 menjadi **Rp1.759.000.000**. Kedua alokasi berstatus `lunas` dan tanggal bayar tetap mengikuti Excel. Pada tahap ini jumlah baris hasil 1.544, dengan 1.483 baris `teralokasi` dan 61 baris `perlu_verifikasi`. Dari 61 baris itu, 14 punya debit sama dengan `Harga` dan 47 punya selisih.

## Cek ulang 34 debit di atas Harga

Saya hitung `DEBIT − Harga` lalu cek rumus `G`, metode bayar kamar, `AIR`, catatan DP, denda, dan pengeluaran refund di tab sekitar. Empat debit yang metode bayar sewanya tercatat QRIS punya pembanding yang cocok.

| Baris | Selisih yang dipisahkan | Pembanding | Alokasi sewa |
| --- | ---: | --- | ---: |
| `Jul '25 (2)` A104 · C14 | Rp314 | `I104` mencatat QRIS untuk sewa. Pada penghuni yang sama di `Aug '25`, `N104–O104` menunjukkan tambahan Rp314 pada pembayaran air lewat QRIS. Debit Juli memakai nominal Rp1.500.314 dan pembayaran air Juli tercatat Rp17.643. | Rp1.500.000 |
| `Sept'25` A81 dan `dec'25` A81 · A17 | Rp71 per baris | Kedua bulan memakai QRIS untuk sewa penghuni yang sama dengan selisih Rp71 persis. Nominal air tercatat terpisah. Pada Oktober dan November metode sewanya sama dengan selisih Rp171. | Rp1.200.000 per baris |
| `oct'25 new` A95 · C4 | Rp86 | `I95` mencatat QRIS. Untuk penghuni yang sama, `Jul '25 (2) G95` berisi `500043+1000043`, dengan total dan selisih yang sama. Air Oktober tercatat tersendiri di `O95–P95`. | Rp1.500.000 |

Total kode unik yang dipisahkan Rp542. Empat pembayaran menjadi `lunas` dengan debit asli, tanggal, dan ID tagihan dari hasil sebelumnya. Alokasi sewa bertambah Rp5.400.000 menjadi **Rp1.764.400.000** pada 1.487 baris. Juli tetap memakai satu versi sumber dan keempat tagihan masing-masing punya satu alokasi.

Sebanyak 30 dari 34 baris masih terbuka. Untuk 17 selisih di bawah Rp1.000, metode bayar sewa, pembanding kode, atau periode tagihannya belum cukup jelas. Misalnya, `Apr '25` A89 mencatat BCA untuk sewa dan QRIS untuk air. Untuk 13 selisih lainnya, catatan belum cukup untuk memisahkan kelebihannya. Contohnya, air di `Apr '25` A82 tercatat Rp11.054 pada 2 April, sedangkan selisih debit sewa tanggal 8 April Rp6.554. Catatan DP Rp500.000 di `Aug '25` A134 juga berbeda dari selisih Rp300.000. `Sept'25` A131 dan `nov'25` A130 masing-masing memuat dua bagian debit saat penghuni berganti, dengan satu tanggal bayar per baris. Denda Rp280.000 pada D13 di Agustus merujuk pembayaran Agustus. Pada tahap ini CSV memuat 57 baris `perlu_verifikasi`.

## Cek ulang 13 debit di bawah Harga

Lima baris bisa diterapkan setelah mencocokkan tarif, DP, dan cicilan. Saya juga pakai tiga baris pembanding yang menyimpan bagian pembayaran untuk tagihan yang sama atau tagihan berikutnya.

| Baris yang diterapkan | Bukti dan alokasi sewa |
| --- | --- |
| `Dec'21` A38 · A15 | `J38` mencatat non-AC. Debit Rp800.000 pada 27 November cocok dengan tarif non-AC dan jatuh tempo 1 Desember. Tab Januari mencatat penghuni berbeda dengan pembayaran Rp1.200.000. Alokasikan Rp800.000 ke Desember. |
| `Jun'22` A35 · A12 | `J35` mencatat penghuni pindah dari A7 pada 29 Juni. Rp800.000 dibayar 4 Juni, sesuai tarif penghuni yang sama di A7 pada April dan Mei. Baris A7 Juni mencatat pembayaran 29 Juni untuk penghuni lain. Tagihan Rp1.200.000 untuk A12 muncul pada Juli. Alokasikan Rp800.000 ke catatan Juni di A12. |
| `Sep '23` A27 · A4 | `Aug '23 J27` mencatat DP Rp300.000 dan tanggal 3. Pembayaran 2 September Rp500.000 melengkapi tagihan September Rp800.000. `Aug '23 H27` mencatat deposit Rp200.000 dan kas September mencatat refund Rp200.000. Dari debit Agustus, Rp400.000 dengan catatan sampai tanggal 27 masih perlu pencocokan tagihan. |
| `Feb '25` A60 · C11 | `Jan '25 J60` merujuk DP Februari dan `Feb '25 J60` menyebut Rp500.000 dibayar pada Januari. Riwayat deposit `R60–S60` Februari mencatat Rp200.000 untuk penghuni tersebut. Alokasikan Rp500.000 dari Januari dan Rp1.000.000 dari Februari ke satu tagihan Rp1.500.000. Pisahkan Rp200.000 dari debit Februari. Refund Rp195.000 pada `Jan '25 H60` dicatat untuk penghuni sebelumnya. |
| `Apr '25` A90 · D13 | `K90` mencatat sisa Rp200.000 pada tanggal 4. Setelah kode QRIS Rp134 dipisah, debit April memuat sewa Rp1.200.000. `May '25 B123` mencatat 4 dan 30 Mei, `G123` memisah Rp205.534 dan Rp1.400.000, dan `K123` menyebut sisa sewa dan air. Alokasikan Rp200.000 pada 4 Mei ke April dan Rp1.400.000 pada 30 Mei ke Mei. Sisa Rp5.534 ditandai untuk cek karena `AIR Plan` Rp5.134 dan `Act` kosong. |

Enam tagihan menghasilkan sembilan alokasi berstatus `lunas`. Tagihan cicilan memakai satu `id_tagihan`, dengan nominal tagihan diisi sekali. Debit Mei D13 juga tercatat sekali meski dibagi ke April dan Mei. Penerimaan sewa bertambah Rp6.700.000 menjadi **Rp1.771.100.000**. CSV memuat 1.496 baris `teralokasi` dan 51 baris `perlu_verifikasi`. Sisa Rp400.000 dan Rp5.534 ditandai terpisah pada baris yang bagian sewanya sudah bisa dipakai.

| Baris yang masih terbuka | Temuan |
| --- | --- |
| `Jan'23` A38 · A15 | Rumus debit Rp1.200.000 dikurangi Rp300.000 cocok dengan catatan refund 25% saat berhenti. Tanggal refund dan aliran kas awal belum bisa dipisahkan. |
| `Feb '24` A27 · A4 | Catatan menyebut permintaan kompensasi peralihan ke AC. Nominal kompensasi yang disepakati belum tercatat. |
| `Sept '24` A26 · A3 | Catatan menyebut saldo lebih Rp200.000, sedangkan selisih debit Agustus Rp100.000 dan rincian penghuni Juli berbeda. Asal saldo belum bisa dicocokkan. |
| `Nov '24` A85 · D8 dan `Dec '24` A82 · D5 | DP Rp200.000 untuk rencana pindah disebut pada kedua tab. Catatan pembatalan masih menyisakan pertanyaan apakah DP masuk sewa D5 dengan debit Rp1.300.000 atau dikembalikan. |
| `May '25` A113 · D3 | Komentar mencatat DP Rp500.000 dan tab Juni merujuk DP yang sama. Rumus debit Juni juga memuat Rp500.000 di antara dua komponen Rp1.100.000, dengan pergantian penghuni. Porsi tiap tagihan belum jelas. |
| `oct'25 new` A93 dan `nov'25` A93 · C2 | DP Rp300.000 Oktober dirujuk di November. Dua debit berjumlah Rp1.700.000 untuk `Harga` Rp1.500.000. Bukti deposit Rp200.000 per transaksi penghuni baru belum ditemukan. |

## Cek sisa debit A4 dan D13

- **A4 · `Aug '23` A27.** `J27` mencatat Rp400.000 sampai tanggal 27 dan DP Rp300.000 untuk tanggal 3. `G27` memisahkan Rp400.000 dari Rp500.000. Bagian Rp500.000 sudah dapat dirinci menjadi DP September Rp300.000 dan deposit Rp200.000 di `H27`. Penghuni Agustus dan September sama, penghuni Juli dan Oktober berbeda. Debit September Rp500.000 sudah melengkapi tagihan September Rp800.000. Saya masukkan Rp400.000 sebagai tagihan sewa Agustus dan catat tanggal bayar 29 Agustus sesuai `B27`. Tanggal 27 menerangkan masa sewa, jadi jatuh tempo Agustus masih kosong.
- **D13 · `May '25` A123.** `K123` menyebut sisa sewa dan air pada debit gabungan. Setelah sisa sewa April Rp200.000 dipisahkan dari komponen Rp205.534, tersisa Rp5.534. `P123` mencatat tanggal air 4 Mei, `N123` berisi `Plan` Rp5.134, dan `O123` (`Act`) kosong. Catatan kas Mei juga belum menunjukkan nominal Rp5.534, jadi jumlah ini masih perlu bukti pembayaran air.

Alokasi sewa bertambah Rp400.000 menjadi **Rp1.771.500.000**. Debit A4 Rp900.000 tercatat sekali untuk dua alokasi. CSV memuat 1.497 baris `teralokasi` dan 51 baris `perlu_verifikasi`.

## Kelengkapan CSV untuk dashboard

Kolom `status_pembayaran` sekarang berisi `lunas` di 1.548 baris berdasarkan konfirmasi pemilik. Hasil pencocokan lama masuk ke `status_pencocokan_excel`, yaitu 1.497 baris `lunas` dan 51 baris `tidak_diketahui`. Pakai status pembayaran untuk tampilan dan kolom alokasi yang sudah terisi untuk KPI penerimaan sewa.

- `nominal_harga_asli` terisi pada 1.539 baris sumber, dan `dd_asli` terisi pada 1.538 baris sumber. Ketiga nilai asli (`DEBIT`, `Harga`, dan `DD`) disimpan sekali per baris sumber, termasuk saat satu debit dibagi ke beberapa alokasi.
- Setiap baris punya tanggal bayar tunggal atau tanggal gabungan. Sebanyak 39 baris memakai tanggal gabungan karena nominal per tanggal belum diketahui.
- Pada tahap ini ada 51 alokasi sewa dan 52 tanggal jatuh tempo yang masih kosong. Nominal penerimaan sewa yang sudah dicocokkan sebesar **Rp1.771.500.000**.

## Kelengkapan alokasi sewa dan jatuh tempo

Saya cocokkan baris yang kosong dengan `Harga`, `DEBIT`, `DD`, catatan Excel, dan tagihan kamar di tab sekitar. Asumsi baru ditandai di CSV serta daftar cek privat. Untuk asumsi satu pembayaran, bagian sewa dibatasi sampai `Harga` atau nilai debit jika lebih kecil. Selisih yang belum jelas tetap terlihat di debit asli. Pada tahap ini, tanggal bayar mengikuti catatan Excel, termasuk beberapa tanggal dengan tahun atau bulan yang meragukan. Lihat [koreksi empat tanggal bayar](#koreksi-empat-tanggal-bayar) untuk hasil tinjauan berikutnya.

| Baris sumber | Dasar alokasi |
| --- | --- |
| `Dec'21` A25, `Nov'22` A29, `Jan'23` N26 dan N33, `Jun'23` A42, `Dec '23` A34 dan A54, `Jun '24` A55 | Pakai nilai sewa dan `DD` bulan lembar. A2 Desember mengikuti pola bayar menjelang awal bulan. A6 November memakai jatuh tempo 30 November meski tab Desember menyebut jadwal baru. Untuk tanggal Januari 2023, Juni 2023, dan Desember 2023 yang meragukan, bulan ditetapkan dari register dan pola kamar di tab sebelah. D5 Juni 2024 memakai Rp1.300.000 karena catatan Juli Rp1.600.000 terkait pergantian penghuni. |
| `Nov '23` A55 | Tanggal 1 Desember cocok dengan `DD` 1. Simpan Rp1.300.000 untuk Desember dan keluarkan catatan Desember berangka tahun 2024 yang mirip. Belum ada bukti pembayaran November yang berdiri sendiri. |
| `Jan'23` A38, `Feb '24` A27, `Sept '24` A26, `Dec '24` A82 | Alokasikan debit yang tercatat. Jan'23 mencatat pengurangan 25% saat berhenti. Feb'24 mencatat permintaan kompensasi AC. Sept'24 menyebut saldo lebih Rp200.000, tetapi asalnya belum cocok. Dec'24 memuat pembayaran tunai Rp1.300.000 dan rujukan DP yang batal. Selisih harga dan debit tersimpan untuk ditelusuri. |
| `Apr'23` A34, `Sep '23` A61, `Jan '24` A30, `Aug '24` A26, `Apr '25` A82, `Jun '25` A100, `Aug '25` A134, `oct'25 new` A128, `dec'25` A66 | Pakai `Harga` sebagai bagian sewa. Komponen lain pada rumus, catatan pindah, DP, atau air belum bisa ditautkan secara pasti. Untuk A3 Agustus, catatan saldo September jadi rujukan, tetapi selisih Rp100.000 Agustus masih di luar alokasi. |
| `Mar '25` A25, A33, A36, A78, A85, A89, `Apr '25` A89, `May '25` A58, A64, A69 dan A115, `Jun '25` A58, `Jul '25 (2)` A66, `Aug '25` A66 dan A123, `Sept'25` A123, `nov'25` A66 | Alokasikan sewa sebesar `Harga`. Pembanding menunjukkan tarif kamar yang sama. Sisihkan tambahan kecil yang belum terbukti sebagai kode unik, termasuk ketika QRIS hanya tercatat untuk air atau kolom sewa menyebut BCA. A8 di lembar Mei memakai periode Mei dan `DD` tanggal 6 berdasarkan tab April–Juni. Tanggal bayar tertulis 7 Maret. |
| `May '25` A113 | Catatan Juni merujuk DP Rp500.000 pada Mei. Alokasikan DP itu sekali ke tagihan Juni. Pakai `DD` tanggal 5 dari awal periode pada tab Juni. Debit gabungan di tab Juni masih ditahan karena memuat DP yang sama dan catatan beberapa penghuni. |
| `Nov '24` A38 | Rumus Rp1.200.000 + Rp650.000, catatan sampai akhir Desember, dan tab Desember yang menyebut bayar di November mendukung dua alokasi. Catat Rp1.200.000 untuk November pada 14 November dan Rp650.000 untuk perpanjangan Desember pada 29 November. Perpanjangan memakai 31 Desember sebagai asumsi jatuh tempo. |
| `Sept'25` A131 dan `nov'25` A130 | Tiap debit Rp2.300.000 memuat Rp700.000 untuk penghuni lama dan Rp1.600.000 untuk penghuni baru. Ambil Rp700.000 dan Rp1.400.000 sebagai dua tagihan sewa. Sisihkan Rp200.000 per debit. Gunakan tanggal bayar dari baris sumber untuk kedua alokasi karena Excel memberi satu tanggal. DD lama diambil dari jadwal lama dan DD penghuni baru dari catatan masuk atau tab berikutnya. |
| `oct'25 new` A93 dan `nov'25` A93 | Catatan November menyebut DP Rp300.000 Oktober. Alokasikan Rp300.000 dan Rp1.200.000 ke satu tagihan November dengan jatuh tempo 5 November. Selisih Rp200.000 diasumsikan deposit awal dan disimpan di luar sewa. |
| `May'23` A59, `Dec '23` A55, `Jun '24` A44, `Aug '24` A55, `Nov '24` A85, `Feb '25` A91 | Kecualikan masing-masing dari alokasi sewa. `May'23` merujuk pembayaran April yang sudah masuk CSV. D5 Desember mirip pencatatan kas pada tab November. A21 Juni dan D14 Februari punya tanggal berdekatan dengan pencatatan nominal yang sama di tab lain. D5 Agustus berbagi tanggal dengan pembayaran gabungan Juli. DP D8 November merujuk rencana pindah yang kemudian batal. |

Untuk tanggal jatuh tempo yang kosong pada tagihan dengan alokasi sebelumnya, asumsi yang dipakai sebagai berikut.

| Kelompok | Dasar tanggal |
| --- | --- |
| 21 baris dengan `DD` 29–31 yang melewati akhir bulan | Pakai hari terakhir bulan tagihan. Tab sekitar menunjukkan pola `DD` yang sama. Contohnya `Feb'23` D2 dan D9 menjadi 28 Februari 2023, sedangkan `Feb '24` A6, D4 dan D11 menjadi 29 Februari 2024. |
| `Feb'23` A9 dan `Jun'23` A10 pada bagian perpanjangan | Pakai jatuh tempo tagihan utama pada debit yang sama, masing-masing 21 Februari dan 25 Juni. |
| `Aug '23` A4, bagian Juni dari `May '24` D2, dan `Jul '25 (2)` A4 | Pakai batas masa sewa sebagai perkiraan. A4 Agustus tanggal 27 mengikuti `J27`. D2 tanggal 10 Juni mengikuti catatan perpanjangan. A4 Juli tanggal 31 mengikuti perpanjangan singkat menjelang jadwal baru 1 Agustus. |
| `Sept '24` D3 penghuni lama, `Apr '25` A14, `Sept'25` C4, `oct'25 new` C11, dan `dec'25` D11 | D3 memakai tanggal 1 dari jadwal lama di Juli–Agustus. A14 memakai 1 April sesuai catatan pindah jadwal dan pembayaran bulan berikutnya. C4 memakai tanggal 6 dari Agustus dan Oktober karena `DD` 12 dan catatan denda September bertentangan. C11 memakai tanggal masuk 13 Oktober. D11 memakai tanggal 16 dari `DD` yang mengandung tanda tambahan. |

Semua 51 baris sumber kini punya nilai alokasi. Sebanyak 45 sumber menghasilkan 48 alokasi asumsi senilai **Rp55.550.000**, dan enam sumber dikecualikan dengan nilai nol. Dari 52 tanggal jatuh tempo yang sebelumnya kosong, 46 terisi. Enam lainnya bertanda `tidak_berlaku` karena barisnya dikecualikan. Estimasi penerimaan sewa jika alokasi asumsi disertakan sebesar **Rp1.827.050.000**. KPI utama berbasis alokasi sebelumnya sebesar **Rp1.771.500.000**.

## Koreksi empat tanggal bayar

Empat keterlambatan di atas 45 hari berasal dari tahun pada kolom `DATE`. Saya cek nilai asli, `DD`, `Harga`, rincian penghuni, dan pembayaran di tab sekitar. Koreksi mengganti tahun pada empat tanggal bayar. Periode tagihan, nominal, dan penanda asumsi mengikuti hasil pencocokan sebelumnya.

| Kamar dan sel Excel | Tanggal tertulis → tanggal CSV | Jatuh tempo | Dasar koreksi | Hasil |
| --- | --- | --- | --- | --- |
| A11 · `Dec '23 B34` | 31 Desember 2024 → 31 Desember 2023 | 27 Desember 2023 (`E34`) | Penghuni dan tarif Rp1.200.000 cocok dengan baris November 2023 dan Januari 2024. Tab Desember 2024 mencatat penghuni lain dengan tarif Rp1.300.000 dan `DD` tanggal 4. | 370 → 4 hari terlambat |
| D4 · `Dec '23 B54` | 29 Desember 2024 → 29 Desember 2023 | 30 Desember 2023 (`E54`) | November 2023 dan Januari 2024 mencatat penghuni yang sama, tarif Rp1.300.000, dan `DD` tanggal 30. Catatan Desember 2024 ada di baris 81 dengan penghuni dan jadwal berbeda. | 365 hari terlambat → 1 hari lebih awal |
| D3 · `Jan'23 O26` | 31 Desember 2023 → 31 Desember 2022 | 1 Januari 2023 (`R26`) | `O28–O29` pada blok yang sama mencatat 30 Desember 2022. Tab Februari 2023 mencatat penghuni dan tarif yang sama, dengan pembayaran Februari tersendiri pada 28 Januari. | 364 hari terlambat → 1 hari lebih awal |
| D10 · `Jan'23 O33` | 31 Desember 2023 → 31 Desember 2022 | 1 Januari 2023 (`R33`) | Tahun mengikuti pola blok Januari. Tab Februari 2023 mencatat penghuni dan tarif yang sama, dengan pembayaran Februari tersendiri pada 31 Januari. | 364 hari terlambat → 1 hari lebih awal |

Setelah proses ulang, skenario yang menyertakan asumsi mencakup 1.494 tagihan dengan tanggal pelunasan yang bisa dihitung. Tingkat tepat waktu naik dari **81,59%** ke **81,79%**, rata-rata pada tagihan yang terlambat turun dari **7,51** ke **2,23 hari**, dan keterlambatan maksimum menjadi **30 hari**. Empat pembayaran tersebut tercatat masing-masing sekali.

## Rekonsiliasi lima selisih tagihan

Pada cek awal, dua tagihan disesuaikan berdasarkan rumus dan catatan Excel. Simpan nilai awal di `nominal_harga_asli` dan pakai nilai bersih di `nominal_tagihan`. Untuk dua baris ini, `status_alokasi_sewa` masih `asumsi` karena riwayat kas refund atau asal saldo lebih belum lengkap. Konfirmasi pemilik pada 3 Desember 2026 menyelesaikan satu kasus lagi, A4 Februari.

| Kamar dan baris sumber | Selisih sebelum | Cek Excel dan keputusan |
| --- | ---: | --- |
| A15 · `Jan'23` baris 38 | Rp300.000 | `J38` mencatat pengembalian 25% saat penghuni berhenti. `G38` menghitung Rp1.200.000 dikurangi Rp300.000. Pakai tagihan bersih Rp900.000. Tanggal kas refund masih perlu bukti tersendiri. |
| A4 · `Feb '24` baris 27 | Rp200.000 | Pemilik mengonfirmasi kompensasi peralihan ke AC. Tagihan bersih Rp1.000.000 sesuai pembayaran. Lihat [cek lanjutan A4](#cek-lanjutan-a4-februari-2024). |
| A3 · `Sept '24` baris 26 | Rp200.000 | `Aug '24 J26` menyebut saldo lebih Rp200.000 untuk September. `Sept '24 J26` mencatat saldo yang sama dan rencana bayar Rp1.000.000. Nilai di `G26` sesuai. Pakai tagihan bersih Rp1.000.000 setelah saldo diperhitungkan. Asal saldo lebih masih terbuka. |
| D5 · `Dec '24` baris 82 | Rp100.000 | `J82` merujuk DP November Rp200.000 untuk rencana pindah yang batal. Pemakaian sebagian DP untuk sewa D5 masih perlu bukti. Lihat [cek lanjutan D5](#cek-lanjutan-d5-desember-2024). |
| D3 · `May '25` baris 113 untuk Juni | Rp900.000 | `Jun '25 K113` merujuk lagi ke DP Mei Rp500.000 dan rumus `G113` sudah memuatnya. DP tetap dihitung sekali. Lihat [cek lanjutan D3](#cek-lanjutan-d3-juni-2025). |

Setelah cek Excel, selisih turun dari Rp1.700.000 ke Rp1.200.000. Konfirmasi A4 menurunkannya lagi menjadi Rp1.000.000 untuk D5 dan D3. Pada tahap itu, total `nominal_tagihan` Rp1.828.050.000 dan total alokasi sewa termasuk asumsi Rp1.827.050.000. Lihat [hasil setelah asumsi](#tinjauan-akhir-53-baris-pencocokan-excel).

### Cek lanjutan D3 Juni 2025

- **Mei (`A113:AH113`).** `B113` mencatat pembayaran 29 Mei. Ada tiga Note. `G113` menyebut DP Rp500.000. `X113` dan `Y113` masing-masing berisi Rp200.000 dengan Note tentang deposit Juni 2024 dan April 2025. `I113` memuat kredit Rp150.000 dengan keterangan refund, tanpa rujukan ke refund Juni. `Jun '25 K113` merujuk DP Mei dan rumus `G113` memuatnya di antara dua komponen Rp1.100.000. CSV sudah membawa DP itu sekali sebagai alokasi asumsi ke Juni.
- **Juni (`A113:Y113`).** Satu-satunya Note ada di `I113`. Isinya mencatat transfer refund Rp900.000 pada 17 Juni kepada pihak yang sama dengan rujukan DP di `K113`, dengan catatan “balikin separo, br masuk seminggu”. Dasar nominal separuh dan bagian DP yang ikut dikembalikan belum tercatat. `T113:W113` memuat deposit Rp200.000 dan tanggal historis sampai April 2025. `B113` berisi tanggal 3, 19, dan 30 Juni, `E113` memuat hari jatuh tempo 5 dan 30, dan `C113` mencantumkan dua nama. Sel-sel itu belum memasangkan tiap Rp1.100.000 ke tanggal, penghuni, atau tagihan. Note refund Rp115.000 di `I112` milik D2. Catatan “sdh diambil 17 Juni” di `K114` berada di baris D4.
- **Juli (`A121:AI121`).** Tidak ada Note di baris 121 pada ketiga salinan Juli. Rumus `G121` berisi Rp300.000 + Rp1.300.000, dengan tanggal 20 dan 28 Juli di `B121`. `SRC-002/1 J121` mencatat tanggal keluar 30 Juli. Catatan Juli dan kas Mei–Juli belum menghubungkan satu pun komponen Rp1.100.000 ke tagihan tertentu.

Pada 3 Desember 2026, pemilik menjelaskan bahwa satu kamar bisa punya dua transaksi dalam bulan yang sama ketika penghuni keluar atau pindah dan kamar langsung terisi. Sebelum asumsi akhir, tagihan Juni Rp1.400.000 dengan alokasi Rp500.000 dan selisih Rp900.000.

### Cek lanjutan A4 Februari 2024

- `Jan '24 C27` dan `Feb '24 C27` mencatat penghuni yang sama. Tarif Januari Rp800.000. Pada Februari, `C27` mencantumkan AC, `F27` berisi Rp1.200.000, dan `B27` serta `G27` mencatat bayar Rp1.000.000 pada 1 Februari. `J27` menyebut permintaan kompensasi tanpa nominal atau catatan persetujuan.
- Rp200.000 di `Feb '24 S27` ada di blok `DEPOSIT`. `Mar '24 J27` menyebut refund deposit penghuni lama dan deposit penghuni baru. Rp200.000 pada `H27` tercatat sebagai kredit, sedangkan `R27` dan `S27` mencatat deposit baru Rp200.000 pada 12 Maret. Riwayat kamar juga mencatat pergantian pada tanggal itu. Catatan ini mendukung pencatatan refund sebagai transaksi deposit yang terpisah dari sewa Februari.

Pada 3 Desember 2026, pemilik mengonfirmasi lewat WhatsApp bahwa selisih Rp200.000 adalah kompensasi saat kamar non-AC diubah menjadi AC. `nominal_tagihan` turun dari Rp1.200.000 ke Rp1.000.000, sesuai debit pada 1 Februari. Alokasi Rp1.000.000 kini berstatus `teralokasi` dan hasil pencocokan `lunas`. `Harga` asli Rp1.200.000 dan debit asli Rp1.000.000 tetap tercatat, masing-masing sekali. Alokasi terverifikasi naik Rp1.000.000 menjadi Rp1.772.500.000. Total alokasi termasuk asumsi sebesar Rp1.827.050.000.

### Cek lanjutan D5 Desember 2024

- Di `Nov '24 A85:X85`, `B85`, `G85`, dan `J85` mencatat DP D8 Rp200.000 pada 27 November untuk rencana pindah pada 8 Desember. `S85` berisi Rp200.000 di blok `DEPOSIT`. Tidak ada Note di baris 85. Nama di `C85` cocok dengan `Dec '24 C82`.
- Di `Dec '24 A82:Y82`, `J82` merujuk DP yang sama dan mencatat rencana itu batal. `F82` berisi Rp1.400.000. Ada dua Note di baris 82. `G82` menjelaskan tunai Rp1.300.000 dan penempatan sementara di blok D. `V82` mencatat deposit Rp200.000 pada 25 Mei 2024. `R82:U82` juga mencatat deposit masuk dan keluar pada April–Mei 2024. Riwayat kamar mencatat tanggal masuk 8 Desember di `D62`.
- `Nov '24 J66` menyebut pindah dari D5 ke C17 dan tambahan tunai Rp100.000. `C66` cocok dengan penghuni D5 Oktober, yang berbeda dari pembayar DP di `Nov '24 C85`. Di D8 pada Desember, `J85` menyebut DP Rp500.000 pada 22 Desember untuk penghuni lain. Kredit Rp186.000 di `H85` belum bisa ditautkan ke DP 27 November.
- Note `Dec '24 V85` mencatat deposit Rp200.000 pada 26 Desember atas nama penghuni D8 yang berbeda. Note yang menyebut Rp100.000 di `Nov '24 F31`, `Dec '24 F31`, dan `Dec '24 F63` ada di baris A8 atau C14. `Jan '25 G82` mencatat Rp1.400.000 untuk penghuni D5 yang sama pada 8 Januari. Note dan catatan kas November–Januari belum menunjukkan pemakaian Rp100.000 dari DP November untuk Desember atau pengembalian DP tersebut.

Pada 3 Desember 2026, pemilik mengonfirmasi penghuni pindah dari D8 ke D5 dan jatuh tempo bergeser dari tanggal 27 ke tanggal 8. `DD` D5 di `Dec '24 E82` sudah mencatat tanggal 8. Jawaban itu belum merinci penggunaan DP Rp200.000. Sebelum asumsi akhir, tagihan D5 Rp1.400.000 dengan alokasi Rp1.300.000 dan selisih Rp100.000.

## Tinjauan akhir 53 baris pencocokan Excel

Periksa `KETERANGAN` dan semua Note pada baris yang sama dari kolom awal blok sampai `DEPOSIT`, mencakup 50 baris sumber. Saat catatan kosong, gunakan `Harga`, `DEBIT`, `DD`, dan pembanding kamar yang sudah diperiksa. Pertahankan asumsi periode dan nominal yang masih sesuai. Misalnya, Note `Aug '25 G134` menyebut deposit, tetapi tidak merinci seluruh selisih Rp300.000. Sewa D16 tetap memakai `Harga` Rp1.300.000. Rincian kelompok lain ada di [catatan alokasi dan jatuh tempo](#kelengkapan-alokasi-sewa-dan-jatuh-tempo) dan rujukan per baris di daftar cek privat.

| Kasus | Asumsi dan dasar | Hasil di CSV |
| --- | --- | --- |
| D5 · Desember 2024 | `Dec '24 J82` merujuk DP D8 Rp200.000 pada 27 November. Pembayaran tunai Rp1.300.000 di `G82` menyisakan Rp100.000 dari `Harga`. Asumsikan Rp100.000 dari DP itu dipakai untuk D5. Peruntukan sisa Rp100.000 belum diketahui. | Masukkan Rp100.000 dari baris sumber November sebagai DP sewa D5. Gabungkan dengan Rp1.300.000 Desember pada satu tagihan Rp1.400.000. |
| D3 · Juni 2025, pembayaran pertama | `K113` merujuk DP Mei Rp500.000. Asumsikan komponen Rp1.100.000 pertama terkait pembayar DP. Rp1.600.000 terdiri dari sewa Rp1.400.000 dan deposit Rp200.000. Refund Rp900.000 pada Note `I113` diasumsikan terdiri dari separuh sewa Rp700.000 dan pengembalian deposit Rp200.000. | Tagihan sewa bersih Rp700.000. Alokasikan Rp500.000 dari DP 29 Mei sekali dan Rp200.000 dari bagian bersih pembayaran 3 Juni. Jatuh tempo 5 Juni mengikuti angka pertama di `E113`. |
| D3 · Juni 2025, pembayaran kedua | `C113` memuat dua nama dan pemilik menjelaskan pergantian penghuni dalam satu bulan. Asumsikan komponen Rp1.100.000 kedua untuk sewa penghuni berikutnya. Tanggal 19 dan 30 Juni tetap gabungan karena pembagian nominal per tanggal belum tercatat. | Tagihan dan alokasi Rp1.100.000, dengan asumsi jatuh tempo 30 Juni dari angka kedua di `E113`. Debit asli Juni Rp2.700.000 tersimpan sekali sebagai rujukan Excel, termasuk DP Mei yang dicantumkan ulang. |

Hasil akhir berisi 1.553 baris. `status_pencocokan_excel` berisi 1.498 `lunas`, 50 `asumsi`, dan 5 `tidak_berlaku` untuk catatan yang dikeluarkan dari sewa. Status pembayaran mengikuti konfirmasi pemilik. Tagihan dan alokasi sewa sama-sama berjumlah **Rp1.828.450.000** jika asumsi disertakan. KPI penerimaan sewa terverifikasi sebesar **Rp1.772.500.000**. Selisih Rp1.000.000 tertutup dalam skenario asumsi.

## Cek empat KPI untuk Gontom

Catatan penyerahan berikut merekam tahap sebelum audit. Lihat [status akhir dan cakupan KPI](#rekonsiliasi-audit-12-desember-2026).

Gontom sudah menggunakan `payments_clean.csv` untuk dashboard dan pekerjaan lainnya. Cakupan tagihan Desember 2021–Desember 2025. Hasil proses ulang cocok dengan seluruh 1.553 baris CSV. Konfirmasi khusus atas hasil review empat KPI dan perlakuan baris asumsi masih dicatat sebagai tindak lanjut di [TASK.md](../TASK.md).

| KPI | Tanpa asumsi | Dengan asumsi |
| --- | ---: | ---: |
| Penerimaan sewa | Rp1.772.500.000 | Rp1.828.450.000 |
| Sisa tunggakan pada tagihan tercatat | Rp0 dari 1.491 tagihan | Rp0 dari 1.538 tagihan |
| Pembayaran tepat waktu | 81,73% (1.163 dari 1.423 tagihan) | 81,85% (1.227 dari 1.499 tagihan) |
| Rata-rata hari keterlambatan | 2,13 hari dari 260 tagihan terlambat | 2,23 hari dari 272 tagihan terlambat |

- Untuk skenario tanpa asumsi, pakai `status_alokasi_sewa = teralokasi`. Sertakan `asumsi` untuk skenario estimasi. Jumlahkan `nominal_alokasi_sewa` untuk penerimaan. Untuk tunggakan, bandingkan total alokasi dengan `nominal_tagihan` sekali per `id_tagihan`. Angka Rp0 hanya mencakup tagihan yang tercatat. Rekap seluruh kos perlu daftar tagihan tanpa pembayaran.
- Untuk KPI waktu, pakai `tanggal_pembayaran` terakhir per tagihan yang sudah lunas dan bandingkan dengan `tanggal_jatuh_tempo`. Skenario tanpa asumsi memakai `status_jatuh_tempo = excel`. Lewati tagihan dengan tanggal pelunasan gabungan saat menghitung KPI waktu. Rata-rata keterlambatan dihitung pada tagihan yang lewat jatuh tempo.
- Untuk mencegah hitung ganda DP dan refund, pakai `nominal_alokasi_sewa` untuk rekap dan `nominal_debit_asli` untuk cek sumber. Pada skenario asumsi, DP Mei D3 Rp500.000 dan pengurangan refund Juni Rp900.000 masing-masing diperhitungkan sekali. Pada D5, hanya Rp100.000 dari DP D8 Rp200.000 masuk sewa. Pengecekan sumber berdasarkan kamar, tanggal, rincian, dan debit tidak menemukan duplikasi di baris yang dipakai.

## Rekonsiliasi audit 12 Desember 2026

Angka pada tahap sebelumnya merekam proses peninjauan. Acuan akhir adalah CSV dengan 1.498 alokasi terverifikasi, 50 alokasi asumsi, dan 5 pengecualian. Tambahan penerimaan dari asumsi sebesar Rp55.950.000. [Checklist Minggu 2](../TASK.md) kini menandai review Gontom selesai.

| Tahap | Tanpa asumsi | Dengan asumsi |
| --- | ---: | ---: |
| ID tagihan unik setelah seleksi alokasi | 1.491 | 1.538 |
| Tagihan setelah seleksi jatuh tempo di `bill_table` | 1.460 | 1.538 |
| Tagihan dengan tanggal untuk KPI waktu | 1.423 | 1.499 |

Tabel KPI di atas memakai seluruh ID pada baris pertama untuk mencocokkan sewa dan tagihan. Setiap ID memiliki total alokasi yang sama dengan nominal tagihannya. [Modul KPI](../src/payment_metrics.py) juga menyaring jatuh tempo sebelum menghitung tunggakan sehingga 31 tagihan dengan tanggal asumsi keluar pada skenario utama. Hasil tunggakan tetap Rp0 pada kedua cakupan. Untuk KPI waktu, 37 dan 39 tagihan lagi keluar karena tanggal pembayaran tunggal tidak tersedia.

## Berkas kerja internal

- Jalankan `python src/data_preparation.py` dari repo dengan `openpyxl` dan `msoffcrypto-tool` tersedia. Script membaca berkas asli dan membuat ulang `payments_clean.csv` serta `cleaning_review.csv`.
- `data/processed/payments_clean.csv` berisi hasil cleaning. Nama, inisial, teks catatan, dan rincian modal dikeluarkan dari hasil. Bulan lembar tetap tersedia untuk menelusuri tanggal lintas bulan.
- `data/interim/cleaning_review.csv` berisi alasan dan lokasi baris untuk cek ulang.
- `data/interim/konfirmasi_pembayaran_gabungan.csv` mencatat keputusan dan asumsi untuk 24 kasus debit gabungan serta satu entri sewa, deposit, dan refund Juli di luar kelompok itu.
- `data/interim/cek_status_pembayaran_315.csv` mencatat bukti Excel dan keputusan penerapan untuk 315 baris yang ditinjau.

CSV di atas disimpan privat dan diabaikan Git. Untuk dibagikan ke AE/FS, ikuti [aturan anonimisasi](anonymization_rules.md) dan gunakan ringkasan atau data sintetis.
