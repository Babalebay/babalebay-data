# Skema Dataset Intent Kos Babalebay

Tim AE sudah menyetujui skema ini. Bagus mencatat konfirmasinya pada 29 November 2026. Satu baris berisi satu pertanyaan berbahasa Indonesia dan satu label intent.

## Format CSV

Pakai CSV UTF-8 dengan pemisah koma dan header `id,text,intent,group_id,split`. Kalau teks berisi koma atau tanda kutip, apit teks dengan tanda kutip ganda. Gandakan tanda kutip ganda di dalam teks.

| Kolom | Isi |
| --- | --- |
| `id` | ID unik dan tetap untuk tiap pertanyaan, misalnya `INT-0001`. |
| `text` | Pertanyaan utuh. Pakai variasi bahasa baku dan sehari-hari. |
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
INT-0001,Tagihan sewa bulan ini udah lunas belum?,check_payment_status,GRP-0001,train
INT-0002,Status tagihan sewa bulan ini sudah lunas atau masih parsial?,check_payment_status,GRP-0001,train
INT-0003,Kapan batas bayar tagihan sewa bulan depan?,check_due_date,GRP-0002,validation
INT-0004,"Untuk sewa bulan April, tanggal berapa terakhir boleh bayar?",check_due_date,GRP-0003,train
INT-0005,Setelah bayar sebagian sisa tagihan bulan ini berapa?,check_outstanding_payment,GRP-0004,train
INT-0006,Tagihan sewa mana saja yang masih perlu kubayar?,check_outstanding_payment,GRP-0005,test
INT-0007,Boleh lihat riwayat pembayaran sewa tiga bulan terakhir?,payment_summary,GRP-0006,validation
INT-0008,Berapa total sewa yang sudah kubayar dari Januari sampai Juni?,payment_summary,GRP-0007,test
INT-0009,Di kos ini ada tempat parkir sepeda nggak?,out_of_scope,GRP-0008,train
INT-0010,Bisa bantu ubah jadwal piket dapur?,out_of_scope,GRP-0009,test
```

## Cek sebelum diserahkan ke AE

- Cek header, ID unik, teks terisi, serta nilai `intent` dan `split`. Bahas label yang meragukan dengan AE.
- Samakan spasi, kapitalisasi, dan tanda baca saat mencari duplikat. Kelompokkan parafrasa dan variasi templat sebelum membagi data. Cek agar tiap `group_id` hanya ada di satu split. Simpan set uji untuk evaluasi. Target Minggu 2 adalah 100 pertanyaan uji, 20 per label.
- Simpan dataset di `data/intent/` dan serahkan lewat kanal privat yang disepakati dengan AE. Pakai pertanyaan sintetis tanpa nama, inisial, ID penghuni asli, atau informasi modal. Lihat [aturan anonimisasi](../reports/anonymization_rules.md).

## Dataset Minggu 2

300 pertanyaan dibuat dari skenario fiktif. Setiap kelompok skenario ditetapkan ke satu split sebelum variasi kalimat ditulis. Kelompok uji disimpan untuk evaluasi.

| Berkas di `data/intent/` | Pertanyaan per label | Total |
| --- | ---: | ---: |
| `train.csv` | 30 | 150 |
| `validation.csv` | 10 | 50 |
| `test.csv` | 20 | 100 |

Jalankan `python src/intent_dataset.py` untuk cek format, distribusi, duplikat, dan kemiripan teks lintas split. Hasil cek kemiripan bisa ditinjau lewat ID pertanyaan. File CSV tetap di luar Git. Review distribusi dan penyerahan ke AE masih terbuka.
