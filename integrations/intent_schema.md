# Draf Skema Dataset Intent Kos Babalebay

Draf ini menunggu kesepakatan tim AE. Dataset ini untuk klasifikasi intent dari pertanyaan berbahasa Indonesia. Setiap baris memuat satu pertanyaan dan satu label intent.

## Format CSV

Gunakan CSV UTF-8 dengan pemisah koma dan header `id,text,intent,group_id,split`. Apit teks yang mengandung koma atau tanda kutip dengan tanda kutip ganda. Gandakan tanda kutip ganda yang muncul di dalam teks.

| Kolom | Isi |
| --- | --- |
| `id` | ID unik dan stabil untuk setiap pertanyaan, misalnya `INT-0001`. |
| `text` | Pertanyaan pengguna yang utuh dan tidak kosong. Gunakan variasi bahasa baku dan percakapan. |
| `intent` | Tepat satu dari lima label di bawah. |
| `group_id` | ID kelompok, misalnya `GRP-0001`. Gunakan ID yang sama untuk parafrasa atau variasi dari skenario atau templat dasar yang sama. Pertanyaan yang berdiri sendiri mendapat ID kelompok tersendiri. |
| `split` | Salah satu dari `train`, `validation`, atau `test`. Seluruh baris dengan `group_id` yang sama berada dalam split yang sama. |

## Label dan batasnya

| Label | Informasi yang diminta |
| --- | --- |
| `check_payment_status` | Status tagihan tertentu, misalnya apakah tagihan sudah dibayar, lunas, atau baru dibayar sebagian. |
| `check_due_date` | Tanggal atau batas waktu membayar tagihan. |
| `check_outstanding_payment` | Sisa nominal yang harus dibayar atau daftar tagihan yang masih tersisa. |
| `payment_summary` | Riwayat pembayaran atau rekap nominal yang sudah dibayar dalam suatu periode. |
| `out_of_scope` | Permintaan di luar empat fungsi pembayaran tersebut, misalnya fasilitas kos atau perubahan jadwal piket. |

Tentukan label dari informasi yang diminta. Pertanyaan tentang apakah tagihan sudah lunas masuk `check_payment_status`. Pertanyaan tentang berapa rupiah yang masih harus dibayar masuk `check_outstanding_payment`. Pertanyaan tentang berapa rupiah yang sudah dibayar selama suatu periode masuk `payment_summary`. Jika satu kalimat memuat beberapa permintaan atau maksudnya ambigu, tinjau bersama AE sebelum memasukkannya ke dataset.

## Contoh sintetis

Semua pertanyaan, ID, dan penempatan `split` di bawah dibuat untuk mengilustrasikan format dan pengelompokan.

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

## Pemeriksaan sebelum handoff ke AE

- Periksa header, ID unik, teks terisi, dan nilai `intent` serta `split` sesuai daftar. Tinjau label yang meragukan bersama AE.
- Cari duplikat setelah menormalkan spasi, kapitalisasi, dan tanda baca untuk pemeriksaan. Kelompokkan parafrasa dan variasi templat sebelum membagi data, lalu pastikan setiap `group_id` muncul di satu split saja. Pertahankan split uji untuk evaluasi. Target Minggu 2 adalah 100 pertanyaan uji, 20 per label.
- Simpan dataset berlabel di `data/intent/` dan serahkan melalui kanal privat yang disepakati dengan AE. Gunakan pertanyaan sintetis tanpa nama, inisial, ID penghuni asli, atau informasi modal sesuai [aturan anonimisasi](../reports/anonymization_rules.md).
