# Temuan dan Rekomendasi Bisnis — KPI Pembayaran Babalebay

**Tanggal:** 9 Desember 2026
**Sumber:** `payments_clean.csv` (1.553 baris, 55 kamar, periode tagihan 2021-12 s/d 2025-12), dihitung dengan `src/payment_metrics.py` skenario `dengan_asumsi` (1.499 tagihan eligible).

## Ringkasan KPI (dengan asumsi)

| KPI | Nilai |
| --- | --- |
| Penerimaan sewa tercatat | Rp1.828.450.000 |
| Tunggakan tercatat | Rp0 (struktural — tidak ada sumber tagihan belum dibayar) |
| Tepat waktu | 81,85% (1.227/1.499 tepat waktu; 272 telat) |
| Rata-rata hari telat | 2,23 hari (hanya tagihan telat) |

## Temuan

### 1. Keterlambatan membaik nyata, bukan hanya noise — tapi 2023–2024 adalah titik terendah

Tingkat tepat waktu per tahun tagihan: **68,4% (2021, n=19)** → 82,5% (2022) → **79,2% (2023)** → 78,7% (2024) → **86,1% (2025)**. Rata-rata hari telat ikut turun: 3,57 hari (2023) → 1,88 hari (2025).

**Interval kepercayaan Wilson 95%** (ketidakpastian sampling, bukan sekadar noise):

| Tahun | n | Tepat waktu | CI 95% |
| --- | --- | --- | --- |
| 2021 | 19 | 68,4% | [46,0% – 84,6%] |
| 2022 | 217 | 82,5% | [76,9% – 87,0%] |
| 2023 | 355 | 79,2% | [74,6% – 83,1%] |
| 2024 | 376 | 78,7% | [74,3% – 82,6%] |
| 2025 | 532 | 86,1% | [82,9% – 88,8%] |
| **Semua** | **1.499** | **81,85%** | **[79,8% – 83,7%]** |

CI 2021 sangat lebar → tidak reliable sebagai baseline. CI 2025 [82,9–88,8] vs 2023 [74,6–83,1] beririsan tipis di ~83% — arah perbaikan didukung, tetapi belum bukti pemisahan tegas; klaim aman: "tepat waktu 2025 kemungkinan lebih tinggi dari 2023–2024".

*Implikasi:* perbaikan 2023→2025 ini konsisten dengan (tapi tidak membuktikan) efektivitas intervensi apa pun sekitar 2024–2025 — perlu tanggal dan deskripsi intervensi dari pemilik untuk klaim yang lebih kuat; verifikasi dulu apa yang berubah.

### 2. Keterlambatan terkonsentrasi di segelintir kamar, bukan sistemik

Dari 55 kamar, **5 kamar** dengan ≥20 tagihan eligible punya tepat waktu di bawah 55% (skenario `dengan_asumsi`): **D8 (42,9%, n=28)**, **D14 (48,1%, n=27)**, **A12 (50,0%, n=46)**, **D6 (51,9%, n=27)**, **D9 (54,5%, n=22)**. Sebaliknya D16, D4, dan A19 mencapai **100%** (n=30–45 — sampel besar; 6 kamar lain juga 100% tetapi n≤19, jangan dikutip sebagai pola). Enam kamar dengan telat terbanyak (A12, A14, D8, A18, D14, D6) menyumbang **36,4%** dari 272 tagihan telat — berarti ~64% sisanya tersebar di kamar lain, jadi penagihan terarah membantu tapi tidak menutup seluruh masalah.

**Pola antar-tahun per kamar bermasalah** (persentase tepat waktu per tahun tagihan):

| Kamar | 2021 | 2022 | 2023 | 2024 | 2025 | Pola |
| --- | --- | --- | --- | --- | --- | --- |
| D8 | – | – | 30% (n=10) | 11% (n=9) | **89% (n=9)** | Memburuk lalu pulih di 2025 |
| D14 | – | – | 45% (n=11) | 50% (n=8) | 50% (n=8) | Konsisten buruk sejak 2023 |
| A12 | 0% (n=1) | 82% (n=11) | 91% (n=11) | **9% (n=11)** | 25% (n=12) | Kolaps mulai 2024 |
| D6 | – | – | 90% (n=10) | **10% (n=10)** | 57% (n=7) | Kolaps di 2024, pulih parsial |
| A14 | 0% (n=1) | 64% (n=11) | 38% (n=8) | 42% (n=12) | **100% (n=10)** | Pulih total di 2025 |
| A18 | 100% (n=1) | 50% (n=12) | 27% (n=11) | 90% (n=10) | 91% (n=11) | Hanya 2023 yang buruk |

Catatan: sel dengan n≤12 per tahun sangat kecil — perlakukan sebagai indikasi pola, bukan bukti statistik per sel. Yang penting adalah **bentuk lompatan**: D14 datar buruk (faktor unit/kebijakan khusus kamar ini?), sementara A12/D6 kolaps mendadak di 2024 dan D8/A14 pulih di 2025 — pola yang lebih cocok dengan **pergantian penghuni** daripada unit yang "dikutuk". Data `payments_clean.csv` tidak memuat identitas penghuni, jadi pembedaan "penghuni tertentu" vs "unit bermasalah" tidak bisa diputuskan dari data ini.

**Uji signifikansi (permutasi, 2.000 iterasi):** statistik chi-square heterogenitas antar-kamar = 238,8 (df=54), **p < 0,0005** — perbedaan antar-kamar jauh melampaui yang diharapkan dari variasi acak. Temuan ini bukan artefak ukuran sampel. **Catatan metodologis:** uji ini memperlakukan tagihan sebagai unit yang dapat dipertukarkan; karena tagihan satu kamar berkorelasi (ICC ≈ 0,13 — estimasi one-way ANOVA, lihat Temuan 8), p-value bersifat *anti-konservatif* — baca sebagai batas bawah, bukan probabilitas terkalibrasi. Magnitudo chi-square (238,8) cukup besar sehingga koreksi ini tidak mengubah kesimpulan.

*Implikasi:* penagihan bisa ditargetkan — 5–6 kamar bermasalah menyumbang ~36% tagihan telat. Untuk interpretasi yang benar, pemilik perlu memberi tahu riwayat okupansi: apakah D14 dihuni orang yang sama sejak 2023 (faktor penghuni) atau ada perubahan fisik/unit; dan apakah A12/D6 memang ganti penghuni di 2024.

### 3. Keterlambatan dangkal: 91% telat ≤3 hari, hanya 7 tagihan >7 hari

Dari 272 tagihan telat: 248 (91%) telat 1–3 hari, 17 telat 4–7 hari, dan hanya 7 tagihan >7 hari (maksimum 30 hari, 2 kasus parah di 2023). Tidak ada pola tunggakan berkepanjangan — tidak ada tagihan yang menunggak berbulan-bulan di data ini.

Dekomposisi "tepat waktu" 81,85% (dari histogram lag, `notebooks/02`): **28,6% tagihan dibayar lebih awal dari jatuh tempo**, 53,3% tepat di tanggal jatuh tempo, dan hanya 18,1% yang melewati jatuh tempo sama sekali. (Persen dibulatkan per kategori — jumlah tepat 81,85%.) Artinya mayoritas penghuni bukan sekadar patuh — banyak yang disiplin membayar di muka.

*Implikasi:* ini gesekan arus kas penghuni (lupa/belum terima gaji), bukan risiko kredit. Denda atau penalti keras tidak sepadan; pengingat otomatis H-3/H-0 lebih tepat sasaran.

### 4. 39 tagihan (2,5%) tidak bisa masuk KPI waktu karena tanggal pembayaran gabungan

Tagihan dengan `tanggal_pembayaran_gabungan` (multi-tanggal dalam satu debit) dikecualikan dari KPI 3–4. Terkonsentrasi di 2024-10 s/d 2025-06. Angka on-time 81,85% dihitung tanpa mereka — jika mereka cenderung telat, angka riil sedikit lebih rendah.

*Implikasi:* untuk akurasi penuh, pemilik perlu memecah nominal gabungan per tanggal (sesuai catatan `cleaning_log.md`); sampai saat itu, laporkan angka sebagai "berdasar tagihan bertanggal pasti".

## Temuan lanjutan (analisis turunan di `notebooks/02_eda_payments.ipynb`)

### 5. Perbaikan berbentuk U, bukan garis naik — dan baru stabil di akhir 2025

Rolling 12 bulan on-time: puncak ~84,8% di **pertengahan 2023** → terendah **75,8% di Juni 2024** → pulih dan baru bertahan ≥85% mulai **Oktober 2025**. Klaim "membaik sejak 2024–2025" terlalu kasar; yang akurat: *memburuk sampai pertengahan 2024, lalu pulih dan stabil di akhir 2025*. Ini memberi dua tanggal konkret untuk ditanyakan ke pemilik (apa yang berubah sekitar pertengahan 2024 dan akhir 2025?).

### 6. Keterlambatan mengikuti pola tanggal gajian, bukan tanggal jatuh tempo

Tanggal pembayaran terbanyak: 25, 28, 30, 1, 29 — menumpuk di akhir/awal bulan, sama seperti tanggal jatuh tempo terbanyak (1, 30, 25). 134 dari 272 telat (49%) dibayar pada tanggal 21–31. Median lag = 0 hari di semua tahun: separuh tagihan dibayar tepat di jatuh tempo; yang telat cenderung menunggu akhir bulan. *Implikasi:* pengingat otomatis sebaiknya dikirim mendekati akhir bulan / tanggal gajian, bukan hanya H-3 dari jatuh tempo.

### 7. Seasonality moderat; bulan "baik" bisa menyimpan telat yang dalam

On-time per bulan kalender: terburuk Oktober (76,3%) dan Juni (77,0%); terbaik Februari (87,7%) dan November (86,5%). Namun rata-rata kedalaman telat justru tertinggi di September (3,8 hari) dan November (3,5 hari) — November on-time tinggi tapi telatnya dalam (pola bimodal). Amplitudo ~11 poin — cukup untuk masuk radar operasional, tidak cukup untuk jadi kebijakan musiman.

### 8. ~13% varian perilaku bayar adalah "karakter kamar" — sisanya per tagihan

ICC one-way ANOVA = **0,130**: sekitar 13% varian on-time antar-kamar bersifat menetap (kamar/penghuni), 87% adalah variasi per tagihan. Design effect ≈ 4,4× — inferensi clustered (mis. uji signifikansi) harus menganggap data efektif lebih kecil dari N=1.499. Ini dasar kuantitatif untuk caveat anti-konservatif pada uji permutasi di Temuan 2.

### 9. Disiplin telat bervariasi: insiden tunggal vs kronis

Median rentetan telat terpanjang per kamar = 1 (kebanyakan telat adalah insiden sesaat). **14 dari 55 kamar** pernah telat ≥4 beruntun; **A12 memegang rekor 11 tagihan telat beruntun** — pola kronis, bukan kebetulan. Streak yang *masih berjalan*: lima kamar punya rentetan telat aktif, tetapi hanya dua yang ≥3 — **D14 (3 beruntun, sedang berlangsung)** dan C6 (3, tapi n=9 — tidak reliable); A4, C4, dan D1 hanya 2 beruntun. Untuk penagihan, D14 adalah satu-satunya kamar masalah dengan streak aktif ≥3 saat ini.

## Rekomendasi

1. **Penagihan terarah:** buat daftar pantau untuk kamar D8, D14, A12, D6, D9 (dan A14/A18 sebagai cadangan) — kontak proaktif sebelum tanggal jatuh tempo, bukan menunggu telat. Minta juga riwayat okupansi kamar-kamar ini ke pemilik untuk membedakan faktor penghuni vs unit.
2. **Pengingat otomatis ringan:** karena 91% telat ≤3 hari dan pembayaran menumpuk di tanggal 21–31, reminder WhatsApp/email sebaiknya dikirim **mendekati akhir bulan / siklus gajian** (bukan hanya H-3 dari jatuh tempo) — menutup sebagian besar kasus tanpa biaya berarti.
3. **Minta pemilik memecah pembayaran gabungan** per tanggal untuk 39 tagihan tersebut — menutup gap 2,5% pada KPI waktu.
4. **Pertahankan pelaporan dua skenario** (`tanpa_asumsi`/`dengan_asumsi`) di dashboard FS — selisih ~Rp56 juta dan 0,1 poin persentase menunjukkan asumsi tidak mengubah kesimpulan, yang penting untuk kredibilitas.

## Keterbatasan

- `tunggakan_tercatat = Rp0` bukan berarti tidak ada tunggakan riil — sumber data hanya memuat tagihan yang sudah dilunasi/dibukukan; rekap tunggakan seluruh kos memerlukan daftar tagihan tanpa pembayaran (lihat `data_dictionary.md`).
- Angka 2021 (n=19) terlalu kecil untuk tren; jangan kutip sebagai baseline.
- **Tren ≠ kausal:** perbaikan 2023→2025 adalah asosiasi waktu, bukan bukti suatu intervensi bekerja — tidak ada tanggal intervensi atau mekanisme assignment yang tercatat. Klaim kausal memerlukan data tambahan.
- Validasi 20 tagihan: **selesai** — 20/20 cocok via penghitungan ulang independen (`reports/validation_20_invoices.md`).
