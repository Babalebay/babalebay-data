# Spesifikasi Fitur: Early Warning Risiko Keterlambatan

**Status:** draft untuk ditinjau tim FS — integrasi ke `notifications.routes.js`
**Sumber analisis:** `notebooks/04_late_payment_risk.ipynb` (dieksekusi, 0 error)
**Tanggal:** 2026-12-17

## 1. Tujuan bisnis

Menandai kamar yang berisiko telat membayar **sebelum** tanggal jatuh tempo, sehingga pengurus dapat mengirim reminder lebih awal (target operasional: skor dihitung **H-3** sebelum `tgl_jatuh_tempo`).

## 2. Mengapa rule-based, bukan model ML

Prototype di notebook 04 membandingkan heuristik vs LogisticRegression vs HistGradientBoosting pada 1.444 tagihan eligible (split temporal train ≤2023 / val 2024 / test 2025):

| Pendekatan | Precision@k | Recall@k | Catatan |
|---|---|---|---|
| Baseline `ot_rate_6m < 0,55` | 44,3% | 37,0% | aturan 1 baris, transparan |
| LogisticRegression | 45,9% | 38,4% | selisih +2,3pp rerata |
| HistGradientBoosting | 29,5% | 24,7% | overfit rezim 2025 |

**Uji signifikansi (paired bootstrap, 2000×):** selisih precision logreg − baseline = +2,3pp dengan **CI95 [−5,1pp, +10,5pp]** → secara statistik tidak bisa dibedakan dari noise. Kesimpulan: *tidak ada bukti ML mengalahkan heuristik*. Framing-nya: rule-based ini adalah **champion** (petahana yang sudah lolos uji); model ML hanya boleh masuk sebagai **challenger** di shadow mode jika suatu saat diuji ulang dan terbukti mengalahkan champion — bukan pengganti yang diasumsikan lebih baik.

Fitur paling prediktif (permutation importance): `avg_lag_3m` dan `lag_prev` — **momentum keterlambatan**, konsisten dengan analisis streak di notebook 02.

## 3. Aturan yang diusulkan (v1, rule-based)

Skor dihitung per `room_id` untuk setiap tagihan eligible yang jatuh tempo dalam H-3 hari ke depan:

```
flag = (on_time_rate_6m < 0,55)  ATAU  (streak_telat_aktif >= 3)
```

dengan:

| Fitur | Definisi | Sumber di web DB |
|---|---|---|
| `on_time_rate_6m` | proporsi tagihan `tgl_lunas <= tgl_jatuh_tempo` dalam 6 `periode_bulan` terakhir yang sudah selesai | `invoices` (`status_tagihan='LUNAS'`, `tgl_lunas`, `tgl_jatuh_tempo`) |
| `streak_telat_aktif` | jumlah tagihan berturut-turut dengan `tgl_lunas > tgl_jatuh_tempo`, dihitung mundur dari periode terakhir | `invoices` |

**Batasan yang wajib dipatuhi:**
- Hanya tagihan dengan `data_source` apa pun boleh dipakai **kecuali** baris `is_merged_payment_date = 1` untuk keputusan berbasis tanggal (lihat divergensi (i) di `integrations/dashboard_contract.md`).
- Tagihan `status_tagihan != 'LUNAS'` (BELUM_BAYAR/SEBAGIAN) **tidak masuk penyebut** on-time rate — samakan dengan definisi DS (`payment_metrics.py`: hanya tagihan settled). Ini sengaja mengikuti KPI 3–4 DS; keputusan akhir menunggu sinkronisasi FS (divergensi (iii)).
- Ambang `0,55` dan `streak >= 3` adalah judgment call — sensitivitas di nb02 menunjukkan D8/D14 stabil di semua kombinasi ambang, tetapi ambang final sebaiknya dikonfirmasi pemilik.
- **Cold-start (kamar tanpa histori):** kamar/hunian baru dengan <6 `periode_bulan` selesai tidak punya `on_time_rate_6m` yang terdefinisi → **perlakukan sebagai netral (tidak flag)** kecuali `streak_telat_aktif >= 3` sudah terpenuhi dari data yang ada; untuk hunian benar-benar baru (0 tagihan selesai), tidak ada sinyal — serahkan ke kebijakan manual pengurus, jangan di-flag otomatis.

## 4. Desain integrasi (sisi web)

1. **Job batch harian** (atau endpoint `POST /api/v1/notifications/early-warning/scan`): untuk setiap invoice `LUNAS`-eligible yang `tgl_jatuh_tempo` jatuh tempo dalam 3 hari dan belum ada `notifications` row bertipe `EARLY_WARNING` untuk `(tenant/room, periode_bulan)` tsb → buat notifikasi.
2. **Payload notifikasi**: `kode_kamar`/`nama_penghuni`, `periode_bulan`, `tgl_jatuh_tempo`, alasan flag (`on_time_rate_6m = x%`, `streak = n`), dan saran aksi (kirim reminder H-3).
3. **Dedup**: unique constraint/logika anti-duplikat per (room, periode_bulan) — jangan kirim ulang tiap scan.
4. **Tidak ada perubahan skema wajib** — `notifications` table yang ada sudah cukup; tambahkan `type='EARLY_WARNING'` (atau kolom `kind` bila belum ada enum — cek `schema.sql` saat implementasi).

## 5. Rencana staging & parity gate

Sebelum integrasi dianggap benar, jalankan baseline parity terhadap backend web lokal:

```bash
# 1. jalankan web lokal (butuh MySQL + env web)
cd ~/projects/babalebay-web && npm run dev   # atau perintah start yang ada

# 2. dari repo DS, baseline parity (token via env, BUKAN token statis)
cd ~/projects/babalebay-data
FS_BASE_URL=http://localhost:3000/api/v1 \
FS_EMAIL=owner@babalebay.local FS_PASSWORD=<password> \
.venv/bin/python scripts/fs_kpi_parity.py --data-source umkm_clean
```

- `--data-source umkm_clean` (default sejak update terakhir) memastikan pembandingan hanya terhadap data impor DS — bukan data `manual`/`synthetic` yang bisa ada di DB lokal.
- **Gate**: semua baris parity harus `OK` sebelum early-warning diaktifkan; selisih yang muncul harus dijelaskan sebagai divergensi terdokumentasi (lihat `integrations/dashboard_contract.md` seksi *Known divergences*), bukan bug baru.
- Setelah integrasi, ulangi parity + verifikasi notifikasi `EARLY_WARNING` muncul tepat untuk kamar yang diharapkan (uji dengan query manual ke `invoices`/`notifications`).

## 6. Di luar scope v1

- Model ML (logreg opsional) — butuh pipeline retraining & monitoring; belum justified oleh data.
- Personalisasi per `nama_penghuni` — butuh data tenant dari DB web (confounder penghuni belum terobservasi di data DS).
- Integrasi kausal (apakah reminder benar-benar menurunkan keterlambatan) — butuh eksperimen/A-B test terpisah; skor ini asosiasi historis, bukan bukti intervensi.
