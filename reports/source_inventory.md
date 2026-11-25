# Inventaris Pembukuan Kos Babalebay 2021–2025

## Daftar berkas

Inventaris mencakup dua berkas Excel dari pembukuan Kos Babalebay yang tersedia di `data/raw/`. Nama referensi di bawah menggunakan 12 karakter pertama SHA-256 berkas terenkripsi agar tiap berkas dapat dikenali di penyimpanan privat.

| ID sumber | Nama referensi dan format | Asal berkas | Tanggal diterima | Periode tercatat | Kelengkapan dan catatan | Status izin pemilik dan tanggal konfirmasi | Cakupan dan batas penggunaan | Referensi bukti izin |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `SRC-001` | Pembukuan hingga Juli 2025 (Excel `.xlsx`, `e440a4a6d30d`) | Pembukuan Kos Babalebay | Belum tercatat | Lembar bulanan Desember 2021–Juli 2025. Lembar pendukung mencakup Januari–November 2021. | **Sebagian.** Lembar bulanan Januari–November 2021 belum tersedia. Ada dua lembar untuk Juli 2025. | Diizinkan dengan batasan, 13 November 2026 | Penggunaan untuk proyek ini. Sembunyikan informasi modal dan tulis nama sebagai inisial. | `IZIN-001` |
| `SRC-002` | Pembukuan Juli 2025–September 2026 (Excel `.xlsx`, `d685f96002b4`) | Pembukuan Kos Babalebay | Belum tercatat | Lembar bulanan Juli 2025–September 2026. Periode dalam lingkup inventaris adalah Juli–Desember 2025, dengan lembar pendukung untuk periode sebelumnya. | **Lengkap** untuk enam bulan pada periode lembar bulanan 2025. Juli 2025 tumpang tindih dengan `SRC-001` dan sebagian nilai tersimpan berbeda. | Diizinkan dengan batasan, 13 November 2026 | Penggunaan untuk proyek ini. Sembunyikan informasi modal dan tulis nama sebagai inisial. | `IZIN-001` |

- **Kelengkapan.** Periode diperiksa dari judul lembar, keterangan periode, dan tanggal di dalam pembukuan. Status `Lengkap` menunjukkan semua lembar bulanan untuk periode yang disebutkan tersedia. Kelengkapan dan akurasi transaksi per bulan masih perlu diperiksa.
- **Izin pemilik.** `IZIN-001` merujuk pada konfirmasi pemilik melalui WhatsApp tanggal 13 November 2026 yang disampaikan oleh Bagus Uswanto. Cakupan berbagi data ke AE/FS belum dirinci dalam konfirmasi tersebut. Simpan berkas asli dan bukti izin di lokasi privat.

## Ringkasan cakupan per tahun

Ringkasan membedakan lembar pembukuan bulanan dari lembar pendukung. Juli 2025 dihitung satu kali dalam cakupan tahunannya. Perbedaan antarlembar Juli 2025 perlu diperiksa sebelum penggabungan data.

| Tahun | ID sumber | Bulan yang tercakup | Bulan atau bagian yang belum tersedia | Status peninjauan |
| --- | --- | --- | --- | --- |
| 2021 | `SRC-001`, `SRC-002` | Januari–November di lembar pendukung pada kedua sumber. Desember di lembar bulanan `SRC-001`. | Lembar pembukuan bulanan Januari–November. | Sebagian |
| 2022 | `SRC-001` (bulanan), `SRC-002` (pendukung) | Januari–Desember (12 bulan). | Semua bulan memiliki lembar pembukuan bulanan. | Lengkap |
| 2023 | `SRC-001` (bulanan), `SRC-002` (pendukung) | Januari–Desember (12 bulan). | Semua bulan memiliki lembar pembukuan bulanan. | Lengkap |
| 2024 | `SRC-001` (bulanan), `SRC-002` (pendukung) | Januari–Desember (12 bulan). | Semua bulan memiliki lembar pembukuan bulanan. | Lengkap |
| 2025 | `SRC-001`, `SRC-002` | Januari–Juli di `SRC-001` dan Juli–Desember di `SRC-002` (12 bulan unik). | Semua bulan memiliki lembar pembukuan bulanan. Lembar Juli perlu dicocokkan. | Lengkap |
