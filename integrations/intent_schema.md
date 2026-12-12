# Skema Dataset Intent Kos Babalebay

Tim AE menyetujui format CSV dan penamaan label. Saya mencatat konfirmasinya pada 29 November 2026. Sesuai masukan AE, pertanyaan memakai sudut pandang pemilik dan pengelola kos. Satu baris berisi satu pertanyaan berbahasa Indonesia dan satu label intent.

## Format CSV

Pakai CSV UTF-8 dengan pemisah koma dan header `id,text,intent,group_id,split`. Kalau teks berisi koma atau tanda kutip, apit teks dengan tanda kutip ganda. Gandakan tanda kutip ganda di dalam teks.

| Kolom | Isi |
| --- | --- |
| `id` | ID unik dan tetap untuk tiap pertanyaan, misalnya `INT-0001`. |
| `text` | Pertanyaan utuh dari sudut pandang pemilik atau pengelola. Pakai bahasa baku dan sehari-hari. |
| `intent` | Tepat satu dari lima label di bawah. |
| `group_id` | ID kelompok, misalnya `GRP-0001`. Satukan parafrasa dan variasi dari skenario atau templat yang sama. Beri pertanyaan yang berdiri sendiri ID kelompok baru. |
| `split` | `train`, `validation`, atau `test`. Semua baris dalam satu kelompok masuk ke split yang sama. |

## Label dan batasnya

| Label | Informasi yang diminta |
| --- | --- |
| `check_payment_status` | Status tagihan tertentu, misalnya sudah dibayar, lunas, atau baru dibayar sebagian. |
| `check_due_date` | Tanggal atau batas waktu membayar tagihan. |
| `check_outstanding_payment` | Sisa yang perlu dibayar atau daftar tagihan yang masih tersisa. |
| `payment_summary` | Riwayat pembayaran atau total yang sudah dibayar dalam suatu periode. |
| `out_of_scope` | Permintaan di luar empat label tadi, misalnya soal parkir atau jadwal piket. |

Pilih label dari yang ditanyakan. Kalau satu kalimat berisi beberapa permintaan atau maksudnya belum jelas, bahas dengan AE sebelum memasukkannya ke dataset.

## Contoh sintetis

Pertanyaan, ID, dan split di bawah semuanya contoh.

```csv
id,text,intent,group_id,split
INT-0001,Tagihan sewa bulan ini untuk kamar yang saya buka sudah lunas belum?,check_payment_status,GRP-0001,train
INT-0002,Tagihan bulan ini untuk kamar yang saya pilih masih parsial atau sudah lunas?,check_payment_status,GRP-0001,train
INT-0003,Kapan tenggat yang tercatat untuk invoice penghuni bulan depan?,check_due_date,GRP-0002,validation
INT-0004,"Untuk tagihan sewa April yang saya kirim, penghuni harus setor paling lambat tanggal berapa?",check_due_date,GRP-0003,train
INT-0005,"Penghuni baru setor sebagian, berapa sisa tagihan bulan ini yang perlu saya tagih?",check_outstanding_payment,GRP-0004,train
INT-0006,Untuk daftar pengingat penagihan sore ini tagihan mana yang masih punya saldo terbuka?,check_outstanding_payment,GRP-0005,test
INT-0007,Bisa tampilkan riwayat setoran sewa penghuni untuk tiga bulan terakhir?,payment_summary,GRP-0006,validation
INT-0008,Berapa total pembayaran sewa yang kami terima dari Januari sampai Juni?,payment_summary,GRP-0007,test
INT-0009,Di mana saya bisa atur tempat parkir sepeda untuk penghuni?,out_of_scope,GRP-0008,train
INT-0010,Bisa bantu saya ubah jadwal piket dapur untuk penghuni?,out_of_scope,GRP-0009,test
```

## Cek sebelum diserahkan ke AE

- Cek header, ID unik, teks terisi, serta nilai `intent` dan `split`. Bahas label yang meragukan dengan AE.
- Samakan spasi, kapitalisasi, dan tanda baca saat mencari duplikat. Kelompokkan parafrasa dan variasi templat sebelum membagi data. Cek agar tiap `group_id` hanya ada di satu split. Simpan set uji untuk evaluasi. Target Minggu 2 adalah 100 pertanyaan uji, 20 per label.
- Simpan dataset di `data/intent/` dan serahkan lewat kanal privat yang disepakati dengan AE. Pakai pertanyaan sintetis tanpa nama, inisial, ID penghuni asli, atau informasi modal. Lihat [aturan anonimisasi](../reports/anonymization_rules.md).

## Dataset Minggu 2

300 pertanyaan memakai skenario fiktif dari pekerjaan pemilik dan pengelola kos, seperti mengecek setoran penghuni, menagih sisa, dan menyiapkan rekap penerimaan. Setiap kelompok skenario ditetapkan ke satu split sebelum variasi kalimat ditulis. Kelompok uji disimpan untuk evaluasi.

| Intent | Train | Validation | Test | Total |
| --- | ---: | ---: | ---: | ---: |
| `check_payment_status` | 30 | 10 | 20 | 60 |
| `check_due_date` | 30 | 10 | 20 | 60 |
| `check_outstanding_payment` | 30 | 10 | 20 | 60 |
| `payment_summary` | 30 | 10 | 20 | 60 |
| `out_of_scope` | 30 | 10 | 20 | 60 |
| **Total** | **150** | **50** | **100** | **300** |

## Panduan pemakaian untuk AE

1. Buka `train.csv`, `validation.csv`, dan `test.csv` sebagai CSV UTF-8. Pakai `text` sebagai masukan model dan `intent` sebagai label. Simpan `id`, `group_id`, dan `split` untuk penelusuran.
2. Latih model dengan `train.csv`. Pakai `validation.csv` untuk memilih konfigurasi model. Setelah konfigurasi dipilih, gunakan `test.csv` untuk evaluasi akhir dan laporkan hasil tiap intent.
3. Saat review, cek apakah kalimat terdengar seperti pertanyaan pemilik atau pengelola kos dan labelnya sesuai. Kirim `id` baris serta usulan perbaikan jika ada. Jika satu pertanyaan direvisi, cek juga parafrasanya dalam `group_id` yang sama dan pertahankan split kelompoknya.
4. Dengan ketiga CSV di `data/intent/`, jalankan `python src/intent_dataset.py` dari repo untuk cek format, distribusi, duplikat, dan kemiripan lintas split.

Validasi lokal lulus pada 1 Desember 2026 untuk 300 pertanyaan dalam 105 kelompok. Set uji berisi 100 pertanyaan, 20 per label.

Tim AI mengonfirmasi dataset intent sudah OK. Penyerahan ketiga CSV lewat kanal privat masih menunggu konfirmasi. Format CSV dan nama label sudah disetujui pada Minggu 1.
