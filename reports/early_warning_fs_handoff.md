# Handoff Implementasi: Early Warning Risiko Keterlambatan (rule-based)

**Untuk:** tim FS (`babalebay-web`)
**Dari:** tim DS (`babalebay-data`)
**Tanggal:** 2026-12-19
**Status:** champion rule-based — artefak referensi sudah teruji silang (Python vs SQL di DB web, hasil identik)

Dokumen ini adalah panduan implementasi lengkap. Spesifikasi bisnis & justifikasi model ada di
`reports/early_warning_spec.md`; dokumen ini fokus ke *apa yang harus dibangun di sisi web*.

---

## 1. Ringkasan fitur

Setiap hari, sistem memindai tagihan yang **jatuh tempo dalam 3 hari ke depan** dan belum lunas.
Untuk setiap kamar terkait, hitung dua fitur historis (semua lag-1, hanya tagihan `LUNAS` yang
sudah selesai):

| Fitur | Definisi |
|---|---|
| `on_time_rate_6m` | proporsi tagihan `tgl_lunas <= tgl_jatuh_tempo` di antara 6 tagihan eligible terakhir sebelum periode tagihan kandidat |
| `streak_telat_aktif` | jumlah tagihan berturut-turut `tgl_lunas > tgl_jatuh_tempo`, dihitung mundur dari tagihan eligible terakhir |

**Aturan flag:**

```
flag = (n_hist_6m >= 6 DAN on_time_rate_6m < 0,55)  ATAU  streak_telat_aktif >= 3
```

**Cold-start:** kamar dengan <6 periode selesai tidak di-flag oleh `on_time_rate` (fitur tidak
terdefinisi); hanya `streak >= 3` yang bisa men-trigger. Kamar tanpa histori sama sekali → tidak
pernah di-flag otomatis.

**Ambang `0,55` dan `streak >= 3` adalah parameter konfigurasi** — jangan hard-code di SQL;
simpan di env (`EW_OT_THRESHOLD`, `EW_STREAK_THRESHOLD`) atau tabel settings.

---

## 2. Yang perlu disiapkan di sisi FS

### 2.1 Migrasi database

`notifications.event_type` adalah ENUM yang belum memuat `EARLY_WARNING`, dan belum ada kolom
dedup. Perlu migrasi (tambahkan ke `migrate-ds.js` atau script migrasi baru):

```sql
ALTER TABLE notifications
  MODIFY event_type ENUM(
    'PAYMENT_SUBMITTED','PAYMENT_APPROVED','PAYMENT_REJECTED',
    'INVOICE_CREATED','INVOICE_UPDATED','TENANT_UPDATED','SECURITY_NOTICE',
    'EARLY_WARNING'
  ) NOT NULL;

ALTER TABLE notifications
  ADD COLUMN dedup_key VARCHAR(80) NULL AFTER data_source,
  ADD UNIQUE KEY uq_notif_dedup (dedup_key);
```

Format `dedup_key` yang disepakati: `EW|<room_id>|<periode_bulan>` — mis. `EW|12|2026-12`.
Unique index membuat insert duplikat gagal dengan aman (Duplicate entry → skip, bukan error).

### 2.2 Service scoring — `src/services/earlyWarning.js`

Query kanonik (sudah diuji pada data `umkm_clean` — hasil identik dengan referensi Python
`scripts/early_warning_flags.py`):

```sql
-- (a) Kandidat: tagihan jatuh tempo dalam H hari ke depan, belum lunas
SELECT i.id AS invoice_id, i.room_id, r.no_kamar, i.periode_bulan,
       i.tgl_jatuh_tempo, i.sisa_tagihan
FROM invoices i
JOIN rooms r ON r.id = i.room_id
WHERE i.tgl_jatuh_tempo BETWEEN :today AND DATE_ADD(:today, INTERVAL :horizon DAY)
  AND i.status_tagihan <> 'LUNAS'
  AND i.sisa_tagihan > 0
  AND (:data_source = '' OR <filter data_source yang sama dengan appendDataSourceFilter>);

-- (b) Fitur per kamar kandidat, untuk periode target :periode
WITH cand AS (
  SELECT DISTINCT room_id FROM invoices
  WHERE periode_bulan = :periode AND <kondisi eligible sama seperti (a)>
),
hist AS (
  SELECT i.room_id,
         (i.tgl_lunas <= i.tgl_jatuh_tempo) AS on_time,
         ROW_NUMBER() OVER (PARTITION BY i.room_id
                            ORDER BY i.periode_bulan DESC, i.id DESC) AS rn
  FROM invoices i
  JOIN cand c ON c.room_id = i.room_id
  WHERE i.status_tagihan = 'LUNAS' AND i.tgl_lunas IS NOT NULL
    AND i.is_merged_payment_date = 0
    AND i.periode_bulan < :periode
    AND <filter data_source>
),
feat AS (
  SELECT room_id,
         AVG(CASE WHEN rn <= 6 THEN on_time END)          AS ot_rate_6m,
         COUNT(CASE WHEN rn <= 6 THEN 1 END)              AS n_hist_6m,
         COALESCE(MIN(CASE WHEN on_time THEN rn END) - 1,
                  COUNT(*))                               AS streak_telat_aktif
  FROM hist GROUP BY room_id
)
SELECT r.no_kamar, f.ot_rate_6m, f.n_hist_6m, f.streak_telat_aktif
FROM feat f JOIN rooms r ON r.id = f.room_id;
```

Filter "eligible" pada histori **wajib**: `status_tagihan='LUNAS'`, `tgl_lunas IS NOT NULL`,
`is_merged_payment_date=0` — ini definisi settled-only yang sama dengan KPI 3–4 pasca-`bb4e9a6`
dan dengan `bill_table()` sisi DS.

### 2.3 Endpoint trigger — `POST /api/v1/notifications/early-warning/scan`

Direkomendasikan endpoint (bukan cron in-process) agar tidak perlu dependency baru dan bisa
dijadwalkan dari luar (cron Linux / Windows Task Scheduler / Vercel Cron).

| Aspek | Spesifikasi |
|---|---|
| Auth | `authenticate` + `authorize('owner')` — sama seperti routes dashboard |
| Request | opsional: `{ "horizon_days": 3, "dry_run": true, "data_source": "umkm_clean" }` |
| `dry_run` | `true` → hitung & kembalikan flag tanpa insert notifikasi (untuk shadow mode & uji) |
| Response | `{ scanned, flagged, notified, details: [{no_kamar, periode_bulan, tgl_jatuh_tempo, on_time_rate_6m, streak_telat_aktif, alasan}] }` |
| Insert | `event_type='EARLY_WARNING'`, `severity='warning'`, `entity_type='room'`, `entity_id=room_id`, `data_source` = sumber invoice, `dedup_key='EW|<room_id>|<periode_bulan>'` |
| Penerima | semua user aktif berperan `owner` **dan** `pengurus` (notifikasi in-app sudah per-user; gunakan `notifyUsers()` yang ada) |
| Judul/pesan | contoh: `"Risiko telat: A-12 (periode 2026-12)"` / `"on_time_rate_6m=33% (<55%), streak=0"` |

### 2.4 Dedup

Andalkan `uq_notif_dedup`: sebelum insert, `INSERT ... ` dan tangkap `ER_DUP_ENTRY` → skip.
Alternatif: `INSERT IGNORE` atau `SELECT` dulu — pilih satu, yang penting satu scan tidak
menghasilkan dua notifikasi untuk (room, periode) yang sama, dan scan ulang di hari yang sama
tidak spam.

### 2.5 Testing

- Unit test service: fixture invoice mini (mis. kamar dengan 6 tagihan, 3 telat → flag;
  kamar baru 2 tagihan → tidak flag).
- Integration test endpoint: `dry_run=true` mengembalikan detail tanpa insert;
  scan dua kali → notifikasi tetap satu (dedup).
- Regresi parity: `fs_kpi_parity.py --all-periods` tetap 0 BEDA (fitur early-warning tidak
  boleh menyentuh `computeDashboardKpi`).

---

## 3. Verifikasi silang yang sudah dilakukan (bukti)

- Query (b) dijalankan pada DB web berisi `umkm_clean` untuk periode **2025-12** → 3 kamar flag:
  **A-12** (ot_rate 33%), **D-13** (50%), **D-03** (50%).
- Referensi Python `scripts/early_warning_flags.py --periode 2025-12` (dengan_asumsi) →
  **hasil identik**: A12, D13, D3. (Format kamar DS `A12` ≡ web `A-12`.)
- Catatan: D-01 sempat muncul di query validasi awal karena kamar itu tidak punya tagihan
  2025-12 — desain kandidat (a)+(b) sudah benar mengecualikannya.

---

## 4. Rollout yang disarankan

1. **Migrasi + deploy endpoint dalam mode `dry_run` default** (atau flag env `EW_DRY_RUN=true`).
2. **Shadow mode 1–2 periode**: jalankan scan harian, bandingkan flag vs outcome aktual
   (apakah kamar yang di-flag memang telat). Target: precision flag ≥ baseline historis (~44%
   pada test 2025 — lihat `early_warning_spec.md` §2).
3. **Aktifkan notifikasi** setelah shadow setara harapan; pilot bisa dibatasi satu blok
   (`data_source`/`kamar` filter) bila perlu.
4. **Parity gate tetap berlaku**: `fs_kpi_parity.py` harus 0 BEDA sebelum dan sesudah.

## 5. Di luar scope v1

- Model ML (logreg) — bukti statistik tidak mendukung (spec §2); hanya challenger di shadow
  mode jika kelak diuji ulang.
- Notifikasi WA — early-warning v1 in-app only; integrasi WA bisa menyusul via template
  `aiClient.js` yang sudah ada.
- Auto-reminder ke penghuni — butuh mapping penghuni & persetujuan owner.

## 6. Referensi cepat

| Dokumen | Isi |
|---|---|
| `reports/early_warning_spec.md` | justifikasi rule-based, definisi fitur, staging plan |
| `scripts/early_warning_flags.py` | referensi Python champion — bisa dipakai untuk diff shadow-mode |
| `notebooks/04_late_payment_risk.ipynb` | eksperimen model & bootstrap (evidence rule-based cukup) |
| `integrations/dashboard_contract.md` | kontrak KPI + known divergences (resolved via `bb4e9a6`) |
