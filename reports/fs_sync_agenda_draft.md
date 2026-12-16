# Draft Pesan Sinkronisasi ke Tim FS (babalebay-web)

> Draft untuk diteruskan ke tim FS — merangkum 5 divergensi yang butuh keputusan di sisi web.
> Dasar: `reports/web_repo_alignment_study.md` (sudah diverifikasi silang) + `integrations/dashboard_contract.md` seksi *Known divergences*.

---

Halo tim FS,

Kami selesai studi keselarasan antara `babalebay-data` (pipeline DS) dan `babalebay-web`. Secara umum arsitektur dan alur impor sudah koheren — `import-ds.js` bekerja sesuai desain. Namun ada **5 titik divergensi** yang perlu diputuskan bersama, karena memengaruhi apakah angka KPI di dua dashboard bisa dianggap sama:

**1. 39 pembayaran gabungan bocor ke KPI 1 bulanan (prioritas tinggi)**
Baris dengan `tanggal_pembayaran_gabungan` di DS dikecualikan dari rekap bulanan, tetapi di web `payments.tgl_bayar` diisi fallback (`import-ds.js` ±264–267) sehingga ikut terhitung saat filter `periode` aktif di KPI 1 (`dashboard.routes.js` ±37–49). Kolom `is_merged_payment_date` sudah ada di `invoices` (`schema.sql:88`) — opsi fix: join `payments.invoice_id` dan kecualikan flag itu di KPI 1, atau propagasikan flag ke level `payments` saat impor.

**2. `monthly_trend` di `/dashboard/summary` pakai basis berbeda**
Web menjumlah `invoices.total_terbayar` per `periode_bulan` (bulan tagihan); DS `monthly_receipts` menjumlah `nominal_alokasi_sewa` per `tanggal_pembayaran` (bulan bayar). Grafik tren dua dashboard bisa berbeda saat ada pembayaran lintas bulan (`dashboard.routes.js` ±265–282 vs `src/payment_metrics.py` ±107–111). Perlu diputuskan: samakan basis, atau beri nama metrik berbeda secara eksplisit.

**3. KPI 3–4: penyebut tagihan belum lunas**
Web memasukkan `BELUM_BAYAR`/`SEBAGIAN` ke `jumlah_tagihan_eligible` dan menghitung overdue vs hari ini (`dashboard.routes.js` ±100–149). DS hanya menghitung tagihan settled (`payment_metrics.py` ±83–92). Untuk data `umkm_clean` (semua LUNAS) hasil identik — divergensi baru muncul saat ada tagihan `manual` belum lunas. Perlu keputusan definisi resmi: settled-only atau live-overdue.

**4. `import-ds.js`: tiga catatan minor**
- Verifikasi pasca-impor memakai `SUM(total_terbayar)` dari `invoices`, bukan `SUM(nominal_bayar)` dari `payments` (±398).
- Re-import DELETE hanya membersihkan `payments`+`invoices` `umkm_clean` — `rooms`/`tenants` lama tidak terhapus (±286–287). Perlu diputuskan apakah itu disengaja.
- `status_jatuh_tempo` non-`asumsi` dipetakan semua ke `'excel'` (±242) — berisiko salah label bila nanti ada nilai `perlu_verifikasi`/`tidak_berlaku` pada baris `teralokasi`.

**5. Dokumentasi kontrak**
`integrations/dashboard_contract.md` di repo kami sudah diperbarui (parameter `data_source`/`from`/`to`/`status_tagihan`, JWT auth, konvensi kamar `A1`↔`A-01`, kelima divergensi di atas). Di sisi web, mohon `docs/API_CONTRACT_BE.md` menjelaskan perbedaan `penerimaan_sewa` (basis `tgl_bayar`) vs `total_terbayar_periode` (basis `periode_bulan`).

**Yang sudah beres di sisi kami:** `fs_kpi_parity.py` kini mengirim `data_source=umkm_clean` default — parity test jadi apples-to-apples.

Boleh kita jadwalkan sesi singkat untuk memutuskan poin 1–3? Poin 4–5 bisa follow-up async. Dokumen lengkap dengan referensi baris: `reports/web_repo_alignment_study.md`.

Terima kasih,
[Gontom — tim DS]
