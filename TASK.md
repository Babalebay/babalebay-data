# TASK.md — Data Science | Capstone A26-CS091

**Proyek:** Pencatatan dan Pemantauan Pembayaran Kos Babalebay  
**Periode:** 20 November–20 Desember 2026  
**Cakupan:** Main Quest Data Science (wajib) + Side Quest yang relevan dengan Project Plan  
**Format:** Checklist mingguan; centang `[x]` setelah ada hasil kerja/bukti yang dapat ditinjau.

## Pembagian Tanggung Jawab

| PIC                           | Fokus utama                                                                                                                                         |
| ----------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Bagus Uswanto**             | Data gathering, data assessing, data cleaning, anonimisasi, data dictionary, serta dataset pertanyaan berlabel untuk tim AI (AE).                   |
| **Muhammad Gontom Eka Surya** | Pertanyaan bisnis, EDA/analisis, empat KPI pembayaran, visualisasi dan dashboard interaktif, serta koordinasi integrasi dengan tim Full-stack (FS). |
| **Bersama**                   | Menyepakati definisi data/metrik, quality check, pengujian 20 tagihan, rekomendasi bisnis, dan dokumentasi hasil DS.                                |

> **Batas proyek:** Tidak membangun model prediksi keterlambatan/okupansi atau fitur lain di luar Project Plan. Pelatihan dan serving model AI adalah tanggung jawab AE; pembangunan aplikasi web/API adalah tanggung jawab FS. DS menyiapkan data, analisis, definisi metrik, validasi, dan hasil yang dapat diintegrasikan.

## Struktur Repository Data Science — Hybrid (Notebook + Modular Python)

Repository **khusus Data Science** disarankan bernama `babalebay-data`. Notebook dipakai untuk eksplorasi dan pelaporan; kode yang perlu dijalankan ulang oleh anggota lain ditempatkan di `src/`. Folder dashboard digunakan untuk **prototipe/visualisasi DS**, sedangkan integrasi ke aplikasi web final dikerjakan bersama tim FS.

```text
babalebay-data/
├── README.md                       # Cara setup, menjalankan analisis, & handoff
├── TASK.md                         # Checklist dan pembagian PIC
├── requirements.txt                # Dependensi Python (pandas, dsb.)
├── .gitignore                      # Lindungi data nyata dan file rahasia
├── data/
│   ├── raw/                        # Data asli owner; lokal/privat, jangan commit
│   ├── interim/                    # Hasil inspeksi/transformasi; lokal/privat
│   ├── processed/                  # Data pembayaran bersih; lokal/privat
│   ├── synthetic/                  # Data contoh sintetis, diberi label jelas
│   └── intent/                     # Dataset train/val/test; privat secara default
├── notebooks/
│   ├── 01_data_assessment.ipynb    # Bagus: inspeksi dan kualitas data
│   ├── 02_eda_payments.ipynb       # Gontom: EDA dan pertanyaan bisnis
│   └── 03_kpi_validation.ipynb     # Gontom: uji hitungan KPI
├── src/
│   ├── data_preparation.py         # Bagus: cleaning dan anonimisasi
│   ├── intent_dataset.py           # Bagus: label, validasi, dan split tanpa kebocoran data
│   └── payment_metrics.py          # Gontom: rumus 4 KPI dan filter
├── dashboard/
│   └── streamlit_app.py            # Gontom: prototipe dashboard interaktif
├── integrations/
│   ├── intent_schema.md            # Bagus -> AE: label dan format dataset
│   ├── dashboard_contract.md       # Gontom -> FS: definisi output metrik/filter
│   └── sample_kpi_response.json    # Contoh respons dengan data sintetis
├── reports/
│   ├── source_inventory.md         # Bagus: asal, izin, dan periode dataset
│   ├── data_dictionary.md          # Bagus: definisi kolom
│   ├── cleaning_log.md             # Bagus: temuan dan tindakan cleaning
│   ├── kpi_definitions.md          # Gontom: rumus dan edge case
│   ├── validation_20_invoices.md   # Bersama: hasil uji manual, tanpa data pribadi
│   └── insights_recommendations.md # Gontom: >=3 temuan dan rekomendasi
└── tests/
    ├── fixtures/                   # Sampel dummy untuk tes, tanpa data pribadi
    └── test_payment_metrics.py     # Cek akurasi KPI dan filter
```

Bagus memimpin pekerjaan di `data/`, `src/data_preparation.py`, `src/intent_dataset.py`, notebook `01`, dan dokumentasi sumber serta dataset. Gontom memimpin `src/payment_metrics.py`, notebook `02–03`, `dashboard/`, serta kontrak KPI dan laporan insight. Keduanya meninjau folder `tests/` dan validasi akhir bersama.

Bagus mengumpulkan, memeriksa, dan membersihkan data privat dari pemilik kos. Gontom memakai dataset bersih untuk EDA, metrik, dan dashboard, lalu menyiapkan spesifikasi dan output teruji untuk FS. Bagus menyiapkan dataset pertanyaan berlabel untuk diserahkan ke AE lewat kanal privat yang disepakati, lengkap dengan skema dan split. Tidak perlu membuat API DS terpisah jika perhitungan dapat diintegrasikan langsung oleh Back-End FS.

**Aturan repository:**

- Jangan commit data asli, hasil olahan berisi informasi sensitif, dataset intent privat, bukti transfer, API key, atau `.env`. Konfigurasikan `.gitignore` minimal untuk `data/raw/`, `data/interim/`, `data/processed/`, `data/intent/`, `.env`, dan file sementara notebook. Bila ada izin publikasi data, tetap pastikan pemeriksaan privasi sebelum commit.
- `data/synthetic/`, `tests/fixtures/`, dan contoh integrasi boleh masuk Git **hanya** jika benar-benar sintetis dan diberi penanda yang jelas; jangan gunakan angka dummy sebagai temuan riil UMKM.
- `README.md` menjelaskan setup (`requirements.txt`), urutan menjalankan notebook/modul, sumber dan keterbatasan data, rumus KPI, cara menguji, serta cara memakai output AE/FS. Gunakan Git branches/PR dan review silang sebelum merge.
- Dashboard Streamlit bersifat **prototipe DS**; syarat hasil akhir tetap dashboard pembayaran yang tersedia di **aplikasi web FS**, terhubung ke data dan mendukung filter periode/status.

## Minggu 1: 20–26 November 2026

**Target:** Sumber data, kebutuhan bisnis, kamus data awal, aturan privasi, dan format dataset intent disepakati.

**Bagus — Data Preparation & Intent Dataset**

- [x] Siapkan kerangka repository DS dan `.gitignore`; pastikan data asli tidak terunggah ke Git.
- [x] Kumpulkan/inventarisasi pembukuan Kos Babalebay **2021–2025** (Excel/PDF) yang diizinkan owner; catat sumber, periode, kelengkapan, dan batas penggunaan.
- [x] Tentukan aturan **anonimisasi** identitas penghuni; pastikan dataset yang dibagikan tidak memuat data pribadi/sensitif tanpa izin. Lihat [aturan anonimisasi](reports/anonymization_rules.md).
- [x] Petakan kolom kamar, tagihan, pembayaran, jatuh tempo, status/persetujuan pembayaran; susun **data dictionary awal**. Lihat [kamus data](reports/data_dictionary.md).
- [x] Bersama AE, sepakati format pertanyaan, label, dan contoh untuk lima intent: `check_payment_status`, `check_due_date`, `check_outstanding_payment`, `payment_summary`, `out_of_scope`. Lihat [skema intent yang disepakati](integrations/intent_schema.md).

AE sudah menyetujui format CSV dan nama lima label. Contoh sudah disesuaikan dengan sudut pandang pemilik dan pengelola kos. Review isi dataset tetap tercatat di Minggu 2.

**Gontom — Business & KPI Planning**

- [x] Siapkan notebook EDA, rancangan `src/payment_metrics.py`, dan format output KPI untuk integrasi FS.
- [x] Rumuskan pertanyaan bisnis yang dapat dijawab oleh data pembayaran kos.
- [x] Definisikan dan dokumentasikan rumus **penerimaan sewa, tunggakan, tingkat pembayaran tepat waktu, dan hari keterlambatan**; tetapkan aturan kasus pembayaran parsial, belum disetujui, data kosong, serta periode pelaporan.
- [x] Tentukan kebutuhan visualisasi dan **filter periode/status** untuk dashboard owner.
- [x] Bersama FS, sepakati struktur data/kontrak output KPI dari database ke dashboard.

**Output Minggu 1:** Inventaris sumber data, aturan anonimisasi, data dictionary awal, daftar pertanyaan bisnis & definisi empat KPI, spesifikasi dataset intent, kesepakatan kebutuhan data dengan FS/AE. **Lokasi repo:** `reports/source_inventory.md`, `reports/data_dictionary.md`, `reports/kpi_definitions.md`, `integrations/intent_schema.md`, `integrations/dashboard_contract.md`.

## Minggu 2: 27 November–3 Desember 2026

**Target:** Dataset pembayaran bersih dan dataset intent siap dipakai AE; analisis awal dapat direproduksi.

**Bagus — Wrangling & Data Handoff**

- [x] Lakukan **assessing data**: tipe/format kolom, nilai kosong, duplikasi, tanggal dan nominal tidak konsisten, serta ketidaksesuaian status pembayaran. Lihat [notebook assessment](notebooks/01_data_assessment.ipynb).
- [x] Lakukan **cleaning** sesuai temuan; dokumentasikan sebelum–sesudah dan alasan perubahan tanpa menghapus/mengubah data demi mengarahkan kesimpulan. Lihat [catatan cleaning](reports/cleaning_log.md).
- [x] Buat data contoh **dummy/sintetis** bila perlu untuk pengujian, dengan label dan penyimpanan **terpisah** dari data operasional UMKM. Lihat [contoh dan hasil uji yang diharapkan](data/synthetic/README.md).
- [x] Susun, bersihkan, dan labeli dataset pertanyaan **lima intent** bersama AE; pisahkan data **train/validation/test** tanpa kebocoran atau duplikasi varian kalimat lintas split. Lihat [ringkasan dataset](integrations/intent_schema.md#dataset-minggu-2).
- [x] Siapkan `train.csv`, `validation.csv`, dan `test.csv` di OneDrive privat untuk tim AI (AE). Validasi lokal lulus untuk 150 train, 50 validation, dan 100 test (20 per label di test).
- [ ] Bagikan tautan OneDrive dan rujukan dokumen GitHub ke tim AI.
- [x] Tim AI mengonfirmasi dataset intent sudah OK.
- [x] Siapkan `data/processed/payments_clean.csv` untuk Gontom. Dataset bersih sudah digunakan Gontom untuk dashboard dan pekerjaan lainnya. Cek ulang 1.553 baris, empat KPI historis, serta penghitungan DP dan refund. Lihat [hasil cek empat KPI](reports/cleaning_log.md#cek-empat-kpi-untuk-gontom).

Lihat [skema dan hasil validasi intent](integrations/intent_schema.md#audit-dan-penyerahan) serta [panduan pemakaian untuk AE](integrations/intent_schema.md#panduan-pemakaian-untuk-ae).

Penerimaan sewa mencapai Rp1.772.500.000 tanpa asumsi dan Rp1.828.450.000 dengan asumsi. Dalam urutan yang sama, tingkat tepat waktu 81,73% dan 81,85%, dengan rata-rata keterlambatan 2,13 dan 2,23 hari pada tagihan yang telat. Tunggakan tagihan tercatat Rp0 pada kedua skenario. Pembukuan mencakup tagihan Desember 2021–Desember 2025. Rekap tunggakan seluruh kos perlu daftar tagihan tanpa pembayaran. Lihat [batas data](reports/data_dictionary.md#pencocokan-dan-keterbatasan-sumber).

**Gontom — EDA & Validasi Definisi Metrik**

- [ ] Konfirmasi hasil review Gontom atas `payments_clean.csv`, empat KPI, dan perlakuan baris asumsi.
- [x] Kerjakan **EDA** pada dataset bersih: periode yang tercakup, pola pembayaran, keterlambatan, tunggakan, dan kualitas data yang membatasi interpretasi.
- [x] Buat perhitungan awal empat KPI dan cocokkan definisinya dengan data/aturan pembayaran yang disepakati.
- [x] Susun rancangan grafik dan contoh hasil filter periode/status untuk dipakai FS pada minggu 3.

**Output Minggu 2:** Dataset pembayaran bersih beserta cleaning log, data dummy terpisah bila digunakan, data dictionary diperbarui, dataset intent train/validation/test + panduan AE, EDA dan perhitungan KPI awal. **Lokasi repo:** `src/data_preparation.py`, `src/intent_dataset.py`, `notebooks/01_data_assessment.ipynb`, `notebooks/02_eda_payments.ipynb`, `reports/cleaning_log.md`; data privat disimpan hanya secara aman di `data/` dan dibagikan ke AE sesuai izin.

## Minggu 3: 4–10 Desember 2026

**Target:** Keempat KPI dan grafik dashboard terhubung ke data aplikasi serta dapat difilter.

**Bagus — Quality Check & Dukungan Integrasi**

- [ ] Verifikasi ulang asal, anonimisasi, konsistensi skema, dan kualitas dataset yang diserahkan kepada AE/FS.
- [ ] Bantu AE menindaklanjuti masalah label, kualitas, atau ketidakseimbangan data intent **tanpa mencampur set uji ke data latih**.
- [ ] Siapkan contoh data pembayaran yang aman untuk menguji alur integrasi database dan dashboard bersama FS/Gontom.

**Gontom — KPI & Dashboard**

- [x] Buat prototipe interaktif di `dashboard/streamlit_app.py` sebagai sarana review KPI sebelum/selama integrasi FS.
- [x] Finalisasi logika/perhitungan **4 KPI**: penerimaan sewa, sisa tunggakan, persentase pembayaran tepat waktu, dan hari keterlambatan.
- [x] Siapkan visualisasi/tabel dan **filter periode serta status** yang relevan bagi owner.
- [x] Integrasikan hasil DS bersama FS ke **dashboard aplikasi web**; gunakan data dari database/sumber yang dapat diperbarui, bukan hanya angka statis.
- [ ] Uji bahwa filter dan perubahan data pembayaran menghasilkan pembaruan metrik/grafik yang sesuai; catat temuan untuk FS.

**Output Minggu 3:** Empat KPI dan grafik dashboard terintegrasi, filter periode/status berjalan, contoh data/kontrak hasil DS, catatan integrasi dan isu yang perlu diperbaiki. **Lokasi repo:** `src/payment_metrics.py`, `dashboard/streamlit_app.py`, `integrations/dashboard_contract.md`, `integrations/sample_kpi_response.json`, `tests/test_payment_metrics.py`.

## Minggu 4: 11–20 Desember 2026

**Target:** Akurasi dashboard terbukti, rekomendasi tersedia, dan dokumen DS siap dikumpulkan.

**Bagus — Audit Data & Dokumentasi**

- [x] Finalisasi data dictionary, catatan sumber/izin, aturan anonimisasi, dan log pengolahan data.
- [x] Finalisasi dokumentasi dataset intent: lima label, distribusi kelas, cara pembuatan data sintetis (jika ada), skema, split train/validation/test, dan cara pemakaian oleh AE.
- [x] Periksa bahwa repositori, laporan, dan bahan demo **tidak mempublikasikan identitas penghuni atau informasi bisnis sensitif** tanpa izin.

Bukti audit 12 Desember 2026 ada di [inventaris dan izin](reports/source_inventory.md#batas-akses-dan-hasil-audit), [kamus CSV](reports/data_dictionary.md#cara-membaca-csv-final), [rekonsiliasi](reports/cleaning_log.md#rekonsiliasi-audit-12-desember-2026), [validasi intent](integrations/intent_schema.md#audit-dan-penyerahan), serta [pemeriksaan privasi materi repo](reports/anonymization_rules.md#hasil-audit-12-desember-2026).

**Gontom — Uji KPI & Business Insight**

- [x] Validasi **empat indikator pada 20 sampel tagihan** menggunakan hitungan manual di spreadsheet; target **100% cocok** dengan dashboard.
- [ ] Verifikasi filter periode/status dan konsistensi data dashboard setelah perubahan/persetujuan pembayaran; catat bukti uji dan perbaikannya bersama FS.
- [x] Tuliskan **minimal tiga temuan dan rekomendasi bisnis** yang relevan, dapat ditelusuri ke analisis, serta menyebutkan keterbatasan data.
- [x] Finalisasi notebook/laporan analisis, visualisasi, definisi rumus, dan panduan interpretasi dashboard.

**Bersama — Finalisasi Capstone**

- [ ] Review silang dataset, perhitungan, hasil uji, dan dokumentasi DS sebelum diserahkan kepada FS/AE.
- [ ] Catat hasil pengujian, bug, status perbaikan, dan masukan UMKM di **Google Sheets Pengujian Tim A26-CS091 / GitHub Issues** sesuai Project Plan.
- [ ] Pastikan kode/hasil analisis DS, kamus data, dataset aman, dan laporan tersedia di repositori/titik serah tim yang disepakati.

**Output Minggu 4:** Bukti uji manual 20 tagihan (100% sesuai), dashboard final, **≥3 temuan/rekomendasi**, laporan analisis DS, data dictionary, dokumentasi dataset intent, dan log pengujian. **Lokasi repo:** `notebooks/03_kpi_validation.ipynb`, `reports/validation_20_invoices.md`, `reports/insights_recommendations.md`, `README.md`.

## Checklist Akhir — Kriteria Selesai (Definition of Done)

### Main Quest Data Science — Wajib

- [ ] Masalah UMKM, peran data, dan pertanyaan bisnis jelas.
- [ ] Tahapan **gathering → assessing → cleaning** serta asal-usul/penanganan data terdokumentasi.
- [ ] Analisis menjawab pertanyaan bisnis, dengan proses, makna hasil, dan rekomendasi yang didukung bukti.
- [ ] Data/hasil analisis dapat dipakai tim AE/FS, lengkap dengan penjelasan cara penggunaannya.
- [ ] Ketepatan data dan hasil analisis diperiksa sebelum dipakai dalam aplikasi.

### Side Quest Data Science — Sesuai Project Plan

- [ ] Dashboard interaktif terintegrasi ke aplikasi web, menampilkan empat KPI dan filter periode/status, serta mendukung pembaruan dari sumber data.
- [ ] Data primer UMKM diprioritaskan; data dummy/sintetis diberi label, alasan, dan batas pemakaian secara jelas.
- [ ] Dataset intent lima kelas diserahkan ke AE dengan pelabelan, data dictionary, dan split train/validation/test yang mencegah leakage.

### Batas Kelulusan Internal DS

- [ ] **20/20 tagihan** sesuai perhitungan manual untuk keempat KPI dan filter yang diuji.
- [ ] **Minimal 3** temuan dan saran bisnis berbasis data selesai.
- [ ] Tidak ada data pribadi/sensitif yang dipublikasikan tanpa izin; tidak ada klaim dari data dummy seolah-olah data nyata.
- [ ] Tidak ada task model prediksi karena berada **di luar cakupan Project Plan**.
