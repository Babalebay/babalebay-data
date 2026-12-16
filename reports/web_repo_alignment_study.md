# Studi Keselarasan Proyek: `babalebay-web` vs `babalebay-data`

> **Konteks:** Kajian keselarasan antara repositori aplikasi web full-stack `babalebay-web` (commit `c4f268f`) dan repositori data science `babalebay-data`. Seluruh temuan diverifikasi langsung dari kode sumber kedua repositori.

---

## 1. Arsitektur & Stack `babalebay-web`

`babalebay-web` adalah aplikasi web manajemen kos (*Kos Babalebay*, Tim Capstone `A26-CS091`) dengan arsitektur *monorepo* Frontend + Backend + Serverless adapter:

- **Frontend (`frontend/`)**: React `19.3.1` dengan bundler Vite `6.4.6` dan `vite-plugin-singlefile` `2.2` (`frontend/package.json:10-19`, `frontend/vite.config.js:1-5`). UI menggunakan komponen kustom (`frontend/src/components/*.jsx`), ikon `lucide-react`, font `@fontsource-variable/plus-jakarta-sans`, serta visualisasi peta kamar 3D menggunakan `three` (`RoomMap3D.jsx`, `LoginKos3D.jsx`). Mendukung mode simulasi (`VITE_USE_MOCK=true`) maupun mode backend REST API (`frontend/src/services/api.js:3`, `frontend/src/services/backend.js:1-15`).
- **Backend (`backend/`)**: Node.js (`>=18.0.0`) + Express `4.21.2` (`backend/package.json:6-25`, `backend/src/app.js:3-23`). Menggunakan validasi skema `joi`, autentikasi JWT (`jsonwebtoken`) + `bcryptjs` + pencabutan token berbasis `token_version`, unggah bukti bayar via `multer` (disimpan ke MySQL `MEDIUMBLOB`), `helmet`/`cors`/`morgan`/rate-limiter, `nodemailer` (OTP reset password), `xlsx` (skrip impor DS), dan `axios` untuk memanggil layanan AI eksternal (`AI_SERVICE_URL`) dengan *fallback* templat lokal (`backend/src/services/aiClient.js:7-46`).
- **Database (`backend/database/schema.sql`)**: MySQL `8.0+` / MariaDB `10.4+` melalui `mysql2/promise` dengan `dateStrings: ['DATE']` dan `timezone: '+07:00'` (`backend/src/config/db.js:8-29`). Terdiri dari 10 tabel: `users`, `rooms`, `tenants`, `invoices`, `payments`, `ai_logs`, `notifications`, `payment_proofs`, `invite_codes`, dan `password_resets` (`schema.sql:18-233`).
- **Deployment (`vercel.json`, `api/index.js`)**:
  - **Vercel**: Build frontend (`npm --prefix frontend run build` → `frontend/dist`), *serverless function* `api/index.js` (`maxDuration: 30`) membungkus `backend/src/app.js`, serta *rewrite* `/api/(.*)` → `/api/index` dan SPA fallback ke `/index.html` (`vercel.json:1-20`, `api/index.js:1-6`).
  - **1-Service Non-Vercel**: Jika `process.env.VERCEL !== '1'` dan `frontend/dist/index.html` tersedia, Express menyajikan file statis React sekaligus API (`backend/src/app.js:134-139`).

---

## 2. Alur Data Pembayaran di `babalebay-web`

### A. Representasi Database (`backend/database/schema.sql`)

1. **`rooms` (`schema.sql:35-48`)**:
   - Kolom kunci: `no_kamar` (`VARCHAR(10)`, unik, format baku `A-01`), `harga_bulanan` (`BIGINT`), `status_kamar` (`ENUM('KOSONG','TERISI','PEMBANGUNAN','PERBAIKAN')`), dan `data_source` (`ENUM('synthetic','umkm_clean','manual')`).
2. **`tenants` (`schema.sql:53-68`)**:
   - Kolom kunci: `room_id` (FK ke `rooms`), `nama_penghuni`, `no_whatsapp`, `tanggal_masuk`, `deposit`, `is_active`, `data_source`.
3. **`invoices` (`schema.sql:74-104`)**:
   - Menyimpan tagihan per penghuni/kamar/periode.
   - Kolom kunci:
     - `external_invoice_id` (`VARCHAR(80) NULL`, unik): menyimpan `id_tagihan` dari `babalebay-data` (mis. `SRC-001/1:A24`) untuk mencegah duplikasi impor.
     - `periode_bulan` (`CHAR(7)`, format `YYYY-MM`).
     - `nominal_tagihan` (`BIGINT`), `total_terbayar` (`BIGINT`), dan `sisa_tagihan` (`BIGINT GENERATED ALWAYS AS (GREATEST(nominal_tagihan - total_terbayar, 0)) STORED` — dihitung otomatis oleh MySQL).
     - `tgl_jatuh_tempo` (`DATE NOT NULL`) dan `tgl_lunas` (`DATE NULL`, tanggal bayar terakhir yang melunasi tagihan).
     - `status_tagihan` (`ENUM('BELUM_BAYAR','SEBAGIAN','LUNAS')`).
     - Metadata DS: `allocation_status` (`ENUM('teralokasi','asumsi')`), `due_date_status` (`ENUM('excel','asumsi','manual')`), `is_merged_payment_date` (`TINYINT(1)`), `data_source` (`ENUM('synthetic','umkm_clean','manual')`).
4. **`payments` (`schema.sql:110-132`) & `payment_proofs` (`schema.sql:189-197`)**:
   - Kolom kunci `payments`: `invoice_id` (FK ke `invoices`), `nominal_bayar` (`BIGINT`), `tgl_bayar` (`DATE NOT NULL`), `metode_bayar` (`ENUM('TRANSFER','QRIS','TUNAI')`), `status_verifikasi` (`ENUM('PENDING','APPROVED','REJECTED')`), `recorded_by`, `approved_by`, `approved_at`, `data_source`.
   - Bukti transfer disimpan sebagai `MEDIUMBLOB` di tabel `payment_proofs` (`schema.sql:189-197`) dan disajikan melalui endpoint terautentikasi JWT.

### B. Alur & Endpoint API Pembayaran

Mengikuti aturan *maker-checker* (`docs/API_CONTRACT_BE.md:63-83`, `docs/USER_GUIDE.md:84-98`):

1. **Tagihan (`backend/src/routes/invoices.routes.js`)**:
   - `GET /api/v1/invoices` & `GET /api/v1/invoices/:id`: daftar & detail tagihan beserta riwayat pembayaran (`invoices.routes.js:14-95`).
   - `POST /api/v1/invoices` (Owner/Pengurus): validasi penghuni aktif, kecocokan `room_id`, kecocokan `data_source` (`manual` vs `synthetic`), dan anti-duplikasi `(tenant_id, periode_bulan)` per sumber (`invoices.routes.js:98-196`).
   - `PUT /api/v1/invoices/:id` (Owner): mengubah `nominal_tagihan`, `tgl_jatuh_tempo`, `catatan`, ditolak jika sudah ada pembayaran `APPROVED` (`invoices.routes.js:199-247`).
2. **Pembayaran (`backend/src/routes/payments.routes.js`)**:
   - `POST /api/v1/payments` (Owner/Pengurus): mencatat pembayaran baru dengan status awal selalu `PENDING` (`payments.routes.js:159-266`). Maksimal 3 pembayaran `PENDING` per tagihan (`payments.routes.js:201-211`), `nominal_bayar <= sisa_tagihan` (`payments.routes.js:197-199`), dan `tgl_bayar <= hari ini WIB` (`backend/src/validators/schemas.js:28-37`). `total_terbayar` pada `invoices` belum berubah.
   - `PATCH /api/v1/payments/:id/approve` (Owner only, `payments.routes.js:270-361`) dan `PATCH /api/v1/payments/:id/reject` (`payments.routes.js:365-439`): berjalan dalam transaksi SQL (`FOR UPDATE`), lalu memanggil `recalculateInvoice()` (`payments.routes.js:28-69`) untuk menjumlahkan `nominal_bayar` dan mengambil `MAX(tgl_bayar)` hanya dari pembayaran berstatus `APPROVED`, kemudian memperbarui `total_terbayar`, `status_tagihan`, dan `tgl_lunas`.
   - `GET /api/v1/payments/:id/proof`: mengunduh bukti transfer dari `payment_proofs` dengan proteksi JWT (`payments.routes.js:117-154`).
3. **Tugas & Dashboard (`tasks.routes.js`, `dashboard.routes.js`)**:
   - `GET /api/v1/tasks/today` (Owner): daftar tagihan belum lunas berstatus `TERLAMBAT`, `JATUH_TEMPO_HARI_INI`, atau `MENDATANG` H-3 (`tasks.routes.js:16-80`).
   - `GET /api/v1/dashboard/kpi` & `GET /api/v1/dashboard/summary` (Owner): menghitung 4 KPI kontrak DS langsung dari MySQL (`dashboard.routes.js:26-377`).

---

## 3. Titik Integrasi dengan `babalebay-data`

### A. Impor Data dari Pipeline DS
Ya, `babalebay-web` memiliki skrip impor khusus di `backend/scripts/import-ds.js` (dijalankan via `npm run db:import-ds -- <path>`). Skrip ini membaca `payments_clean.xlsx` atau `payments_clean.csv` secara lokal/CLI, mengelompokkan baris berdasarkan `id_tagihan`, menormalisasi `kode_kamar` ke format `A-01`, membuat entri `rooms` dan `tenants` samaran (`Penghuni A-01`), lalu memasukkan data ke `invoices` dan `payments` (langsung berstatus `APPROVED`) dengan label `data_source = 'umkm_clean'` (`import-ds.js:197-385`). Tidak ada endpoint HTTP untuk mengunggah `payments_clean.csv` langsung dari UI web.

### B. Perhitungan KPI: Web (`dashboard.routes.js`) vs DS (`src/payment_metrics.py`)

`babalebay-web` tidak memanggil kode Python `babalebay-data` saat runtime; ia mereplikasi logika `integrations/dashboard_contract.md` ke dalam query SQL di `computeDashboardKpi()` (`dashboard.routes.js:26-196`). Sementara itu, `babalebay-data/scripts/fs_kpi_parity.py` disiapkan untuk menguji paritas antara `src/payment_metrics.py` dan `GET /api/v1/dashboard/kpi`.

| Aspek / Metrik | `babalebay-data` (`src/payment_metrics.py`) | `babalebay-web` (`backend/src/routes/dashboard.routes.js`) |
| :--- | :--- | :--- |
| **Skenario `tanpa_asumsi`** | `status_alokasi_sewa == 'teralokasi'` (KPI 1) + `status_jatuh_tempo == 'excel'` (KPI 2–4) (`payment_metrics.py:15-19, 32-39`) | `i.allocation_status = 'teralokasi'` (KPI 1–4) + `i.due_date_status != 'asumsi'` pada `timeEligibleExpr` (KPI 3–4) (`dashboard.routes.js:34-36, 73-75, 100-102`) |
| **Skenario `dengan_asumsi`** | `status_alokasi_sewa in {'teralokasi','asumsi'}` + `status_jatuh_tempo in {'excel','asumsi'}` (`payment_metrics.py:15-19`) | Tanpa filter `allocation_status` & tanpa filter `due_date_status` (`dashboard.routes.js:27, 100-102`) |
| **KPI 1 (`penerimaan_sewa`)** | `sum(nominal_alokasi_sewa)` pada baris skenario, difilter bulan `tanggal_pembayaran` (`payment_metrics.py:66-72`) | `SUM(p.nominal_bayar)` pada `payments APPROVED`, difilter `DATE_FORMAT(p.tgl_bayar, '%Y-%m')` (`dashboard.routes.js:31-67`) |
| **KPI 2 (`tunggakan_tercatat`)** | Per `id_tagihan`: `max(nominal_tagihan) - sum(alokasi)` di-clip `>= 0`, difilter `periode_tagihan` (`payment_metrics.py:52, 75-81`) | `SUM(i.sisa_tagihan)` (`GENERATED ALWAYS AS GREATEST(nominal_tagihan - total_terbayar, 0)`), difilter `i.periode_bulan` (`schema.sql:82`, `dashboard.routes.js:76-78, 109`) |
| **KPI 3 (`persen_tepat_waktu`)** | Hanya tagihan dengan `due` dan `lastpay` terisi (`dropna`); `mean(lastpay <= due)` (`payment_metrics.py:83-86`) | `jumlah_tepat_waktu / jumlah_tagihan_eligible`; `timeEligibleExpr` **tidak** mensyaratkan `LUNAS`/`tgl_lunas IS NOT NULL` (`dashboard.routes.js:116-123, 161`) |
| **KPI 4 (`hari_keterlambatan_rata_rata`)** | Rata-rata `(lastpay - due).days` khusus tagihan dengan `days > 0` (`payment_metrics.py:87-92`) | Rata-rata `DATEDIFF(tgl_lunas, tgl_jatuh_tempo)` (untuk `LUNAS` telat) **dan** `DATEDIFF(todayWib, tgl_jatuh_tempo)` (untuk `sisa_tagihan > 0` lewat jatuh tempo) (`dashboard.routes.js:131-139`) |
| **Kasus `eligible = 0`** | Mengembalikan `None` (`null` di JSON) (`payment_metrics.py:86, 91`) | Mengembalikan `null` (`dashboard.routes.js:161-165`) |

---

## 4. Inkonsistensi & Gap Koordinasi

1. **Tanggal Pembayaran Gabungan (`tanggal_pembayaran_gabungan`) Masuk ke Filter Bulanan KPI 1 di Web**
   - **Di `babalebay-data`**: Terdapat 39 baris di `data/processed/payments_clean.csv` dengan `tanggal_pembayaran` kosong dan `tanggal_pembayaran_gabungan` terisi. Sesuai `reports/kpi_definitions.md:21` dan `src/payment_metrics.py:68-69, 109`, baris ini **tetap masuk total keseluruhan**, tetapi **dikeluarkan dari rekap/filter bulanan `periode`**.
   - **Di `babalebay-web`**: Karena `schema.sql:114` mewajibkan `payments.tgl_bayar DATE NOT NULL`, skrip `backend/scripts/import-ds.js:264-267` mengisi `tgl_bayar` dengan `fallbackMergedDate || tglJatuhTempo`. Akibatnya, saat `/api/v1/dashboard/kpi?periode=YYYY-MM` dipanggil, 39 pembayaran gabungan tersebut **ikut terhitung** di bulan tersebut dan menghasilkan angka KPI 1 yang berbeda dengan `payment_metrics.py`.

2. **Definisi `monthly_trend` di `/dashboard/summary` Tidak Konsisten dengan KPI 1**
   - **Di `babalebay-data`**: `monthly_receipts()` (`src/payment_metrics.py:107-111`) dan grafik tren di `dashboard/streamlit_app.py:91-97` mengelompokkan penerimaan sewa berdasarkan bulan `tanggal_pembayaran`.
   - **Di `babalebay-web`**: Query `monthlyTrend` pada `backend/src/routes/dashboard.routes.js:265-282` menghitung `COALESCE(SUM(i.total_terbayar), 0) AS penerimaan_sewa` yang dikelompokkan berdasarkan `i.periode_bulan` (bulan tagihan, bukan bulan bayar). Hal ini bertentangan dengan catatan lintas-bulan di `OverviewPage.jsx:249-263` dan membuat grafik tren di web (`TrendPage.jsx:219-229`) berbeda dari grafik tren di Streamlit jika terjadi pembayaran lintas bulan.

3. **Perbedaan Penyebut & Pembilang KPI 3–4 untuk Tagihan Belum Lunas**
   - **Di `babalebay-data`**: `src/payment_metrics.py:83` hanya menghitung tagihan yang sudah memiliki `lastpay` (`dropna(subset=["due", "lastpay"])`).
   - **Di `babalebay-web`**: `dashboard.routes.js:100-149` memasukkan tagihan berstatus `BELUM_BAYAR` dan `SEBAGIAN` ke `jumlah_tagihan_eligible`, serta menghitung tagihan belum lunas yang lewat `todayWib` ke `jumlah_tagihan_telat` dan `hari_keterlambatan_rata_rata`. Untuk data historis `umkm_clean` (semuanya `LUNAS`) hasilnya identik, namun begitu ada data operasional `manual` yang belum lunas, hasil KPI 3–4 web akan menyimpang dari rumus `payment_metrics.py`.

4. **Penanganan Baris Tanpa `periode_tagihan`/`tanggal_jatuh_tempo` & `status_jatuh_tempo` di `import-ds.js`**
   - `import-ds.js:229` langsung melewati baris jika `!noKamar || !periodeBulan || !tglJatuhTempo`, padahal di `payment_metrics.py:66-72` baris `teralokasi` tanpa `periode_tagihan`/`tanggal_jatuh_tempo` tetap dihitung pada KPI 1 total.
   - `import-ds.js:242` memetakan semua `status_jatuh_tempo` selain `'asumsi'` menjadi `'excel'`. Pada `payments_clean.csv` saat ini (1.553 baris), 5 baris `tidak_berlaku` kebetulan berstatus `dikecualikan` sehingga sudah tersaring di `import-ds.js:215`. Namun bila di pembaruan data mendatang terdapat baris `teralokasi` dengan `status_jatuh_tempo = 'perlu_verifikasi'` (`reports/data_dictionary.md:23`), `import-ds.js` akan keliru melabelinya sebagai `'excel'`.
   - Selain itu, `import-ds.js:398` memverifikasi `penerimaan_sewa` dengan `SUM(total_terbayar)` dari `invoices` alih-alih `SUM(nominal_bayar)` dari `payments`, dan `import-ds.js:286-287` melakukan `DELETE` atas baris `data_source = 'umkm_clean'` di tabel `payments` dan `invoices` saja setiap kali re-import — baris `rooms` dan `tenants` ber-`data_source='umkm_clean'` tidak ikut terhapus.

5. **Format ID Kamar (`A1` vs `A-01`) dan Nilai Balik `kamar`**
   - `babalebay-data` memakai format `A1` (`payments_clean.csv`, `integrations/dashboard_contract.md:11`, `streamlit_app.py:58-62`), sedangkan `babalebay-web` menormalisasi seluruhnya ke `A-01` (`schema.sql:33`, `formatters.js:43-49`, `import-ds.js:220`).
   - Pada `dashboard.routes.js:28, 170`, parameter `?kamar=A1` dinormalisasi ke `A-01` untuk query SQL, tetapi field `kamar` di respons JSON tetap mengembalikan input mentah (`"A1"`), sementara `available_rooms` di `/dashboard/summary` mengembalikan `"A-01"`.

6. **Cakupan Filter `fs_kpi_parity.py` & AI `payment_summary`**
   - `babalebay-data/scripts/fs_kpi_parity.py:82-86` hanya mengirim `skenario`, `periode`, dan `kamar` ke `/api/v1/dashboard/kpi` tanpa parameter `data_source=umkm_clean`, padahal `dashboard.routes.js:16-24` mendukung filter `data_source` dan database web dapat berisi data `manual`/`synthetic` tambahan.
   - Endpoint `POST /api/v1/ai/query` untuk intent `payment_summary` (`backend/src/routes/ai.routes.js:243-259`) mengunci `allocation_status = 'teralokasi'` saja dan menjumlahkan `i.total_terbayar` per `i.periode_bulan`, bukan `p.nominal_bayar` per `p.tgl_bayar`.

---

## 5. Rekomendasi Konkret

1. **Selaraskan Penanganan `tanggal_pembayaran_gabungan` pada KPI 1 Bulanan**:
   - Kolom `is_merged_payment_date TINYINT(1)` sudah ada pada tabel `invoices` (`schema.sql:88`), bukan `payments`. Opsi perbaikan: (a) pada `dashboard.routes.js:37-49`, join `payments` ke `invoices` dan kecualikan `i.is_merged_payment_date = 1` saat filter periode/`from`/`to` aktif untuk KPI 1; atau (b) propagasikan flag yang sama ke level `payments` saat impor (`import-ds.js:371-377`) bila join dianggap mahal.
2. **Perbaiki Sumber `monthly_trend` di `/api/v1/dashboard/summary`**:
   - Ubah atau pisahkan agregasi `monthlyTrend` di `dashboard.routes.js:265-282`: gunakan `SUM(p.nominal_bayar)` per `DATE_FORMAT(p.tgl_bayar, '%Y-%m')` untuk metrik `penerimaan_sewa` (kas masuk), dan beri nama berbeda (mis. `total_terbayar_tagihan`) jika ingin tetap menampilkan realisasi berdasarkan `i.periode_bulan`.
3. **Kunci Kesepakatan Definisi KPI 3–4 untuk Tagihan Belum Lunas**:
   - Putuskan bersama tim FS apakah dashboard web memakai definisi *settled-only* (sama seperti `payment_metrics.py:83`, hanya `status_tagihan = 'LUNAS' AND tgl_lunas IS NOT NULL`) atau definisi *live-overdue* seperti `dashboard.routes.js:116-139` saat ini. Jika berbeda, dokumentasikan secara eksplisit di `integrations/dashboard_contract.md` agar tidak dianggap bug saat uji paritas.
4. **Perkeras `import-ds.js` dan `fs_kpi_parity.py`**:
   - Di `import-ds.js:242`, petakan `status_jatuh_tempo` secara eksplisit (`excel`, `asumsi`, `perlu_verifikasi`/`tidak_berlaku`) dan perluas `ENUM` `due_date_status` di `schema.sql:87` bila perlu, serta gunakan `SUM(nominal_bayar)` dari `payments` pada tahap verifikasi (`import-ds.js:398`).
   - Di `babalebay-data/scripts/fs_kpi_parity.py:82-86`, tambahkan argumen CLI `--data-source` (default `umkm_clean`) agar pembandingan terhadap backend web yang sudah terisi data `manual`/`synthetic` tetap valid.
5. **Perbarui Dokumentasi Kontrak Kedua Repo**:
   - Perbarui `integrations/dashboard_contract.md` di `babalebay-data` untuk mencantumkan: aturan autentikasi JWT, parameter tambahan (`data_source`, `from`, `to`, `status_tagihan`), konvensi normalisasi `kode_kamar` (`A1` ↔ `A-01`), dan kesepakatan perilaku KPI 3–4 untuk tagihan belum lunas.
   - Perbarui `docs/API_CONTRACT_BE.md` di `babalebay-web` agar menjelaskan perbedaan `penerimaan_sewa` (berbasis `tgl_bayar`) dan `total_terbayar_periode` (berbasis `periode_bulan`).
