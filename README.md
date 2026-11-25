# Babalebay Data Science

Repository untuk pengumpulan, eksplorasi, dan pembersihan dataset proyek Capstone tim **Babalebay**.

## Ruang Lingkup
- Pengumpulan data (*data collection*) dan *Exploratory Data Analysis* (EDA).
- Pembersihan data (*data cleaning*) dan *preprocessing*.
- Penyediaan *dataset* siap latih (*clean dataset*) untuk tim AI Engineer.

## Penyimpanan Data

- Simpan pembukuan asli dan bukti transfer di `data/raw/`, hasil inspeksi di `data/interim/`, hasil pembersihan di `data/processed/`, serta dataset pertanyaan berlabel di `data/intent/`. Git mengabaikan isi keempat folder ini selain penanda `.gitkeep`.
- Gunakan `data/synthetic/` dan `tests/fixtures/` hanya untuk data contoh yang sepenuhnya sintetis. Tandai data tersebut sebagai sintetis sebelum memasukkannya ke Git.
