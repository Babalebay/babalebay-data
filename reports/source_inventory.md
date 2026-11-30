# Inventaris Pembukuan Kos Babalebay 2021–2025

## Berkas sumber

Kedua berkas Excel (`.xlsx`) diterima lewat email dari pemilik kos dan tersimpan di `data/raw/`. Untuk mengenali berkas, gunakan 12 karakter awal SHA-256 dari berkas terenkripsi.

| ID sumber | SHA-256 (awal) | Tanggal diterima | Bukti tanggal terima | Lembar bulanan           | Catatan                                                                           |
| --------- | -------------- | ---------------- | --------------------- | ------------------------ | --------------------------------------------------------------------------------- |
| `SRC-001` | `e440a4a6d30d` | 12 November 2026 | `SRC-001-email.png`   | Desember 2021–Juli 2025  | Januari–November 2021 hanya ada di lembar pendukung. Juli 2025 punya dua lembar.  |
| `SRC-002` | `d685f96002b4` | 28 Oktober 2026  | `SRC-002-email.png`   | Juli 2025–September 2026 | Juli–Desember 2025 tercakup penuh. Ada lembar pendukung untuk periode sebelumnya. |

## Ringkasan cakupan per tahun

| Tahun | Lembar bulanan                                        | Lembar pendukung                 | Cakupan bulanan |
| ----- | ----------------------------------------------------- | -------------------------------- | --------------- |
| 2021  | Desember di `SRC-001`                                 | Januari–November di kedua berkas | Sebagian        |
| 2022  | Januari–Desember di `SRC-001`                         | `SRC-002`                        | Lengkap         |
| 2023  | Januari–Desember di `SRC-001`                         | `SRC-002`                        | Lengkap         |
| 2024  | Januari–Desember di `SRC-001`                         | `SRC-002`                        | Lengkap         |
| 2025  | Januari–Juli di `SRC-001`, Juli–Desember di `SRC-002` | Tidak dirinci                    | Lengkap         |

Cakupan dicek dari judul lembar, keterangan periode, dan tanggal di pembukuan. `Lengkap` berarti semua lembar bulanan untuk tahun itu tersedia. Lembar pendukung Januari–November 2021 mencakup catatan meter air. Baris dengan masalah isi atau akurasi tetap perlu ditinjau.

Hasil cleaning memakai `SRC-001` lembar 45 sebagai satu-satunya versi Juli 2025. Dari 54 baris di versi itu, 44 lolos dan 10 ditahan untuk cek ulang. Alasan pemilihan dan perbedaan antarversi ada di [catatan cleaning](cleaning_log.md#versi-juli-2025).

Lembar 12 di `SRC-002` (Juni 2026) dipakai sebagai contoh untuk memperjelas pemetaan judul periode, `Harga`, dan `DD`. Cakupan CSV hasil cleaning tetap 2021–2025. Lihat [cek pemetaan Juni 2026](data_dictionary.md#cek-pemetaan-dari-lembar-juni-2026).

## Izin pemilik

Kedua berkas boleh dipakai untuk proyek ini dengan dua syarat. Sembunyikan informasi modal dan tulis nama penghuni sebagai inisial. Saya Bagus Uswanto menerima konfirmasi lewat WhatsApp pada 13 November 2026 (`IZIN-001`). Izin berbagi data ke AE/FS belum dirinci. Simpan berkas asli dan bukti izin di tempat privat.
