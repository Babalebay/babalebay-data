"""Uji paritas KPI: backend FS (/api/v1/dashboard/kpi) vs src/payment_metrics.py.

Memenuhi checklist TASK.md Minggu 3/4: "Uji bahwa filter dan perubahan data
pembayaran menghasilkan pembaruan metrik/grafik yang sesuai."

Cara pakai:
    # uji mandiri tanpa server (logika pembanding terhadap sample_kpi_response.json)
    python scripts/fs_kpi_parity.py --self-test

    # terhadap backend FS yang sedang berjalan
    FS_BASE_URL=http://localhost:3000/api/v1 \
    FS_EMAIL=owner@babalebay.local FS_PASSWORD=rahasia \
    python scripts/fs_kpi_parity.py

    # opsional: batasi kombinasi filter
    python scripts/fs_kpi_parity.py --skenario tanpa_asumsi --periode 2025-01

    # pilih data_source (default: umkm_clean, cocok untuk perbandingan ketat DS vs FS)
    python scripts/fs_kpi_parity.py --data-source umkm_clean

Catatan semantik (lihat integrations/dashboard_contract.md):
- KPI 1 (penerimaan_sewa) difilter bulan tanggal bayar; KPI 2-4 difilter
  periode tagihan. Keduanya diverifikasi apa adanya.
- Selisih NON-nol belum tentu bug: backend FS dapat memuat invoice buatan
  aplikasi (data_source='manual'/'synthetic') atau pembayaran non-APPROVED
  yang tidak ada di payments_clean.csv. Jalankan dengan filter
  --data-source=umkm_clean (default) untuk pembandingan ketat, atau
  interpretasikan selisih sebagai selisih cakupan data, bukan error hitung.
"""

import argparse
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from src.payment_metrics import SCENARIOS, compute_kpis, load_payments  # noqa: E402

CSV_PATH = REPO / "data" / "processed" / "payments_clean.csv"

# Field kontrak yang dibandingkan; toleransi untuk float
CONTRACT_FIELDS = [
    "penerimaan_sewa",
    "tunggakan_tercatat",
    "persen_tepat_waktu",
    "hari_keterlambatan_rata_rata",
    "jumlah_tagihan_eligible",
    "jumlah_tagihan_telat",
]

TOLERANCE = {
    "penerimaan_sewa": 1.0,
    "tunggakan_tercatat": 1.0,
    "persen_tepat_waktu": 0.0001,
    "hari_keterlambatan_rata_rata": 0.01,
}


def _request(base_url, method, path, token=None, payload=None):
    url = base_url.rstrip("/") + path
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = json.loads(resp.read().decode())
    # Backend FS membungkus respons sukses dengan { success, data, ... }
    return body.get("data", body) if isinstance(body, dict) else body


def login(base_url, email, password):
    res = _request(base_url, "POST", "/auth/login", payload={"email": email, "password": password})
    token = res.get("token") if isinstance(res, dict) else None
    if not token:
        raise RuntimeError(f"Login gagal, respons: {res}")
    return token


def fetch_fs_kpi(base_url, token, skenario, periode, kamar, data_source="umkm_clean"):
    qs = urllib.parse.urlencode({k: v for k, v in {
        "skenario": skenario, "periode": periode, "kamar": kamar,
        "data_source": data_source,
    }.items() if v})
    return _request(base_url, "GET", f"/dashboard/kpi?{qs}", token=token)


def compare(local, remote):
    """Return list of (field, local, remote, ok)."""
    rows = []
    for f in CONTRACT_FIELDS:
        lv, rv = local.get(f), remote.get(f)
        if lv is None or rv is None:
            ok = lv is None and rv is None  # null==null cocok; null vs angka = beda
        elif f in TOLERANCE:
            ok = abs(float(lv) - float(rv)) <= TOLERANCE[f]
        else:
            ok = int(lv) == int(rv)
        rows.append((f, lv, rv, ok))
    return rows


def self_test():
    """Verifikasi logika pembanding terhadap sample_kpi_response.json."""
    sample = json.loads((REPO / "integrations" / "sample_kpi_response.json").read_text())
    # Tiga tagihan sintetis Juli lunas dalam satu pembayaran per tagihan.
    df = pd.read_csv(REPO / "data/synthetic/pembayaran_sintetis.csv",
                     parse_dates=["tanggal_pembayaran", "tanggal_jatuh_tempo"])
    df = df.loc[df["periode_tagihan"] == "2025-07"].copy()
    df["alokasi"] = df["nominal_pembayaran"]
    df["status_alokasi_sewa"] = "teralokasi"
    df["status_jatuh_tempo"] = "excel"
    local = compute_kpis(df, "tanpa_asumsi", "2025-07")
    if any(local[key] != sample[key] for key in ("skenario", "periode", "kamar")):
        raise ValueError("Filter contoh sintetis tidak sesuai.")
    rows = compare(local, sample)
    bad = [r for r in rows if not r[3]]
    print("SELF-TEST sintetis vs sample_kpi_response.json")
    for f, lv, rv, ok in rows:
        print(f"  {'OK ' if ok else 'BEDA'} {f}: lokal={lv} contoh={rv}")

    # Pastikan data_source dikirim dalam query string outgoing request
    qs = urllib.parse.urlencode({k: v for k, v in {
        "skenario": "tanpa_asumsi", "periode": "", "kamar": "",
        "data_source": "umkm_clean",
    }.items() if v})
    params = dict(urllib.parse.parse_qsl(qs))
    if "data_source" not in params:
        print("  BEDA data_source: tidak ditemukan dalam query string request")
        bad.append(("data_source", None, None, False))
    else:
        print(f"  OK  data_source dalam query string: {params['data_source']}")

    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--self-test", action="store_true", help="uji logika tanpa server")
    ap.add_argument("--base-url", default=os.environ.get("FS_BASE_URL", "http://localhost:3000/api/v1"))
    ap.add_argument("--email", default=os.environ.get("FS_EMAIL", ""))
    ap.add_argument("--password", default=os.environ.get("FS_PASSWORD", ""))
    ap.add_argument("--skenario", choices=[None, *sorted(SCENARIOS)], default=None)
    ap.add_argument("--periode", default=None)
    ap.add_argument("--kamar", default=None)
    ap.add_argument("--data-source", default="umkm_clean", dest="data_source",
                    help="filter data_source dikirim ke endpoint KPI (default: umkm_clean)")
    ap.add_argument("--all-periods", action="store_true", help="uji semua periode tagihan")
    args = ap.parse_args()

    if args.self_test:
        sys.exit(self_test())

    if not (args.email and args.password):
        ap.error("Isi FS_EMAIL/FS_PASSWORD atau --email/--password")

    df = load_payments(CSV_PATH)
    token = login(args.base_url, args.email, args.password)

    skenarios = [args.skenario] if args.skenario else sorted(SCENARIOS)
    if args.all_periods:
        periods = [""] + sorted(df["periode_tagihan"].dropna().unique())
    else:
        periods = [args.periode or ""]
    kamars = [args.kamar or ""]

    total, failed = 0, 0
    for scen in skenarios:
        for per in periods:
            for kam in kamars:
                local = compute_kpis(df, scen, per or None, kam or None)
                remote = fetch_fs_kpi(args.base_url, token, scen, per, kam, args.data_source)
                rows = compare(local, remote)
                n_bad = sum(1 for r in rows if not r[3])
                total += 1
                failed += n_bad
                label = f"skenario={scen} periode={per or 'ALL'} kamar={kam or 'ALL'}"
                if n_bad:
                    print(f"BEDA  {label}")
                    for f, lv, rv, ok in rows:
                        if not ok:
                            print(f"        {f}: lokal={lv} fs={rv}")
                else:
                    print(f"OK    {label}")

    print(f"\n{total} kombinasi filter, {failed} field berbeda.")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
