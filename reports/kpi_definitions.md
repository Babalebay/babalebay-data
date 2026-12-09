# Definisi Empat KPI Pembayaran Kos Babalebay

Dokumen ini mengunci rumus, kasus tepi, dan judgment call untuk empat KPI yang disepakati dengan FS/AE. Sumber data: `data/processed/payments_clean.csv` (1.553 baris, 21 kolom — kamus data di `reports/data_dictionary.md`). Implementasi: `src/payment_metrics.py`; uji: `tests/test_payment_metrics.py`.

## Skenario

Setiap KPI dihitung dalam dua skenario, mengikuti `TASK.md` Minggu 2:

| Skenario | Baris `status_alokasi_sewa` yang dipakai | `status_jatuh_tempo` yang dipakai |
| --- | --- | --- |
| `tanpa_asumsi` | `teralokasi` saja | `excel` saja |
| `dengan_asumsi` | `teralokasi` + `asumsi` | `excel` + `asumsi` |

Baris `dikecualikan` tidak pernah masuk hitungan KPI.

## KPI 1 — Penerimaan Sewa

- **Rumus:** `sum(nominal_alokasi_sewa)` atas baris pembayaran dalam skenario.
- **Filter periode:** bulan dari `tanggal_pembayaran` (`YYYY-MM`). Filter kamar: `kode_kamar`.
- **Kasus tepi:**
  - Baris dengan `tanggal_pembayaran` kosong (penerimaan gabungan multi-tanggal di `tanggal_pembayaran_gabungan`) tetap masuk total, tetapi tidak masuk rekap bulanan — dilaporkan terpisah sampai nominal per tanggal diketahui (sesuai README).
  - `nominal_alokasi_sewa` kosong = belum diketahui; tidak dihitung sebagai nol.
  - **Catatan asimetri (disengaja):** filter KPI 1 hanya memakai `status_alokasi_sewa`; baris `teralokasi` dengan `status_jatuh_tempo=asumsi` tetap masuk KPI 1 pada `tanpa_asumsi` tetapi tidak masuk KPI 3–4. Dampak terukur: 31 baris, Rp35.150.000. Alasannya: uang yang diterima tetap uang diterima walaupun tanggal jatuh temponya hasil asumsi — tetapi tagihan itu tidak layak dinilai tepat waktu.
- **Hasil terverifikasi (4 Des 2026):** tanpa asumsi **Rp1.772.500.000**; dengan asumsi **Rp1.828.450.000** — sama persis dengan angka di `TASK.md`.

## KPI 2 — Sisa Tunggakan Tercatat

- **Rumus:** per `id_tagihan`, `max(nominal_tagihan) − sum(nominal_alokasi_sewa)`, dijumlahkan bila positif.
- **Level:** tagihan, bukan baris pembayaran — beberapa pembayaran untuk satu tagihan dijumlahkan dulu.
- **Keterbatasan yang diketahui:** CSV hanya memuat tagihan yang punya pembayaran tercatat. Tagihan tanpa pembayaran sama sekali tidak ada di data; rekap tunggakan *seluruh* kos memerlukan daftar tagihan lengkap (sudah dicatat di `data_dictionary.md`). Angka ini adalah tunggakan atas tagihan yang tercatat.
- **Hasil terverifikasi:** **Rp0** pada kedua skenario — semua tagihan tercatat lunas atau memiliki alokasi yang menutup nominalnya.

## KPI 3 — Persentase Pembayaran Tepat Waktu

- **Unit analisis:** tagihan (`id_tagihan`), bukan baris pembayaran.
- **Rumus:** `count(tagihan lunas sebelum/sesuai jatuh tempo) / count(tagihan eligible)`.
- **Tanggal pelunasan tagihan:** `max(tanggal_pembayaran)` dari baris-baris tagihan itu (pembayaran terakhir yang melunasi).
- **Eligible:** tagihan dengan `tanggal_jatuh_tempo` dan `tanggal_pembayaran` terisi, dan `status_jatuh_tempo` sesuai skenario.
- **Tepat waktu:** tanggal pelunasan ≤ tanggal jatuh tempo (hari yang sama dihitung tepat waktu).
- **Kasus tepi:**
  - Tagihan dengan tanggal pembayaran gabungan/kosong keluar dari penyebut (tidak dapat ditentukan tanggal pastinya).
  - Tagihan `status_jatuh_tempo = perlu_verifikasi` keluar dari penyebut — tanggalnya belum pasti.
  - `status_pembayaran` tidak dipakai sebagai syarat; semua baris berstatus `lunas` menurut konfirmasi pemilik.
- **Hasil terverifikasi:** **81,73%** (tanpa asumsi, n=1.423 tagihan) dan **81,85%** (dengan asumsi, n=1.499).

## KPI 4 — Rata-rata Hari Keterlambatan

- **Rumus:** rata-rata `(tanggal_pembayaran_terakhir − tanggal_jatuh_tempo)` dalam hari, hanya atas tagihan yang **telat** (`days > 0`), dalam satuan hari kalender.
- **Unit:** sama dengan KPI 3 — tagihan eligible yang telat.
- **Kasus tepi:** pembayaran sebelum jatuh tempo tidak masuk rata-rata (days negatif diabaikan, bukan diperhitungkan sebagai "lebih cepat").
- **Hasil terverifikasi:** **2,13 hari** (tanpa asumsi, 260 tagihan telat) dan **2,23 hari** (dengan asumsi, 272 tagihan telat).

## Filter Dashboard

- `periode` (`YYYY-MM`): KPI 1 memfilter bulan `tanggal_pembayaran`; KPI 2–4 memfilter `periode_tagihan` tagihan.
- `kamar`: `kode_kamar` — KPI 1 memfilter baris pembayaran; KPI 2–4 memfilter kamar tagihan.
- Tagihan dengan `periode_tagihan` kosong tidak muncul saat filter periode aktif.

## Pertanyaan Bisnis (draft, menunggu review)

1. Bagaimana tren penerimaan sewa per bulan selama 2021–2025, dan apakah ada musiman?
2. Bagaimana tingkat ketepatan waktu berubah per tahun — membaik atau memburuk?
3. Kamar atau blok mana yang paling sering membayar terlambat?
4. Seberapa besar perbedaan KPI antara skenario tanpa dan dengan asumsi — apakah kesimpulan stabil?
5. Kapan saja tunggakan tercatat pernah muncul, dan apa polanya?

## Judgment call yang dikunci (untuk replikasi)

1. Unit KPI 3–4 adalah **tagihan**, tanggal pelunasan = pembayaran **terakhir** (`max`), bukan per baris.
2. Skenario `dengan_asumsi` memasukkan baris `asumsi` **dan** tagihan `status_jatuh_tempo=asumsi` — keduanya diperlukan untuk mereproduksi 81,85%/2,23 hari.
3. Tagihan tanpa tanggal bayar pasti dikeluarkan dari penyebut KPI 3–4, bukan diasumsikan tepat waktu.
4. Filter periode KPI 1 = bulan pembayaran; KPI 2–4 = periode tagihan.
