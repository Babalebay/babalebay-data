# Babalebay Data Science

Repository untuk pengumpulan, eksplorasi, dan pembersihan dataset proyek Capstone tim **Babalebay**.

## Ruang Lingkup

- Kumpulkan, periksa, dan bersihkan pembukuan pembayaran untuk analisis internal tim DS.
- Siapkan pertanyaan sintetis berlabel untuk pelatihan dan evaluasi tim AE.

## Setup

Pakai Python 3.12. Dari folder utama repo, buat dan aktifkan lingkungan Python, lalu pasang dependensi.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Di PowerShell Windows, buat lingkungan dengan `py -3.12 -m venv .venv`, lalu aktifkan dengan `.\.venv\Scripts\Activate.ps1`.

## Jalankan pekerjaan DS

1. Simpan kedua Excel asli dan catatan kata sandi `.txt` di `data/raw/`. Cocokkan berkas dengan [inventaris pembukuan](reports/source_inventory.md).
2. Untuk mengulang assessment, buka `notebooks/01_data_assessment.ipynb` dengan kernel Python dari `.venv` dan jalankan semua sel. Jika perlu antarmuka notebook, pasang dengan `python -m pip install jupyterlab`, lalu buka dengan `jupyter lab notebooks/01_data_assessment.ipynb`. Notebook membuat daftar cek di `data/interim/assessment_review.csv`.
3. Jalankan `python src/data_preparation.py` untuk membuat ulang `data/processed/payments_clean.csv` dan `data/interim/cleaning_review.csv`. Lihat [kamus data](reports/data_dictionary.md) untuk arti kolom dan [catatan cleaning](reports/cleaning_log.md) untuk baris yang ditahan serta batas pemakaian hasil.
4. Setelah menerima `train.csv`, `validation.csv`, dan `test.csv` lewat kanal privat, simpan di `data/intent/` dan jalankan `python src/intent_dataset.py` untuk validasi. Lihat [panduan AE](integrations/intent_schema.md#panduan-pemakaian-untuk-ae) untuk penggunaan tiap split.

Untuk rekap kas harian, pakai `tanggal_pembayaran` dan laporkan debit dengan beberapa tanggal secara terpisah sampai nominal per tanggal diketahui. Cek [hasil pengolahan ulang](reports/cleaning_log.md#hasil-pengolahan-ulang) dan [24 kasus yang masih menunggu konfirmasi pemilik](reports/cleaning_log.md#tindak-lanjut-24-debit-gabungan-di-atas-harga). Daftar per kasus di `data/interim/konfirmasi_pembayaran_gabungan.csv` berasal dari penelusuran lanjutan.

## Uji cleaning

Jalankan tujuh tes dari folder utama repo setelah mengaktifkan `.venv`. Tes memakai contoh sintetis untuk memeriksa pencocokan cicilan, duplikasi, dan jatuh tempo.

```bash
python -m unittest discover -s tests -p 'test_data_preparation.py'
```

## Penyimpanan Data

- Simpan pembukuan asli dan bukti transfer di `data/raw/`, hasil inspeksi di `data/interim/`, hasil pembersihan di `data/processed/`, serta dataset pertanyaan berlabel di `data/intent/`. Git mengabaikan isi keempat folder ini selain penanda `.gitkeep`.
- Gunakan `data/synthetic/` dan `tests/fixtures/` hanya untuk data contoh yang sepenuhnya sintetis. Tandai data tersebut sebagai sintetis sebelum memasukkannya ke Git.
