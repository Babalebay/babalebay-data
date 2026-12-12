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

Untuk rekap sewa harian, pakai `tanggal_pembayaran`. Laporkan penerimaan dengan beberapa tanggal secara terpisah sampai nominal per tanggal diketahui. Pakai [catatan asumsi](reports/cleaning_log.md#asumsi-untuk-10-kasus-terakhir) saat menafsirkan hasil cleaning. Daftar per kasus di `data/interim/konfirmasi_pembayaran_gabungan.csv` adalah catatan cek manual yang melengkapi hasil script. Untuk rekap tunggakan lengkap, perlu sumber tagihan yang mencakup tagihan tanpa pembayaran dan periode yang belum tersedia.

## Uji cleaning

Jalankan tes dari folder utama repo setelah mengaktifkan `.venv`. Tes memakai contoh sintetis untuk memeriksa pencocokan cicilan, pemisahan deposit dan refund, duplikasi, dan jatuh tempo.

```bash
python -m unittest discover -s tests -p 'test_data_preparation.py'
```

## Audit dan demo

Repo privat ini khusus DS. [Hasil audit 12 Desember](reports/anonymization_rules.md#hasil-audit-12-desember-2026) menjelaskan materi yang boleh ditampilkan. Untuk demo FS, gunakan [contoh sintetis](integrations/dashboard_contract.md) dan jalankan `python scripts/fs_kpi_parity.py --self-test`. Prototipe Streamlit membaca data historis privat.

## Penyimpanan Data

- Simpan pembukuan asli dan bukti transfer di `data/raw/`, hasil inspeksi di `data/interim/`, hasil pembersihan di `data/processed/`, serta dataset pertanyaan berlabel di `data/intent/`. Git mengabaikan isi keempat folder ini selain penanda `.gitkeep`.
- Gunakan `data/synthetic/` dan `tests/fixtures/` hanya untuk data contoh yang sepenuhnya sintetis. Tandai data tersebut sebagai sintetis sebelum memasukkannya ke Git.
