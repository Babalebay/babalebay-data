"""Perhitungan empat KPI pembayaran Kos Babalebay dari payments_clean.csv.

Definisi dan kasus tepi mengikuti reports/kpi_definitions.md.
"""

import argparse
from pathlib import Path

import pandas as pd

DATE_COLS = ("tanggal_pembayaran", "tanggal_jatuh_tempo")
NUM_COLS = ("nominal_debit_asli", "nominal_harga_asli", "nominal_alokasi_sewa", "nominal_tagihan")

# Skenario sesuai TASK.md Minggu 2: baris 'asumsi' hanya masuk skenario kedua.
SCENARIOS = {
    "tanpa_asumsi": {"teralokasi"},
    "dengan_asumsi": {"teralokasi", "asumsi"},
}
DUE_STATUS = {"tanpa_asumsi": {"excel"}, "dengan_asumsi": {"excel", "asumsi"}}


def load_payments(path):
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    for col in DATE_COLS:
        df[col] = pd.to_datetime(df[col], errors="coerce")
    for col in NUM_COLS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["alokasi"] = df["nominal_alokasi_sewa"].fillna(0)
    return df


def _scenario_rows(df, scenario):
    return df[df["status_alokasi_sewa"].isin(SCENARIOS[scenario])].copy()


def bill_table(df, scenario):
    """Satu baris per id_tagihan: tagihan, total alokasi, jatuh tempo, pembayaran terakhir."""
    d = _scenario_rows(df, scenario)
    d = d[d["status_jatuh_tempo"].isin(DUE_STATUS[scenario])]
    bills = (
        d[d["id_tagihan"].astype(str).str.strip() != ""]
        .groupby("id_tagihan")
        .agg(
            tagihan=("nominal_tagihan", "max"),
            alokasi=("alokasi", "sum"),
            due=("tanggal_jatuh_tempo", "max"),
            lastpay=("tanggal_pembayaran", "max"),
            periode_tagihan=("periode_tagihan", "max"),
            kode_kamar=("kode_kamar", "max"),
        )
    )
    bills["tunggakan"] = (bills["tagihan"].fillna(0) - bills["alokasi"]).clip(lower=0)
    return bills


def compute_kpis(df, scenario="tanpa_asumsi", period=None, room=None):
    """Empat KPI untuk satu skenario.

    period: 'YYYY-MM' — KPI1 memfilter bulan tanggal_pembayaran; KPI2-4
    memfilter periode_tagihan tagihan. room: kode kamar (mis. 'A1').
    """
    if scenario not in SCENARIOS:
        raise ValueError(f"Skenario tidak dikenal: {scenario}")
    rows = _scenario_rows(df, scenario)

    # KPI 1 — penerimaan sewa: baris pembayaran, filter bulan pembayaran.
    r = rows
    if period:
        r = r[r["tanggal_pembayaran"].dt.strftime("%Y-%m") == period]
    if room:
        r = r[r["kode_kamar"] == room]
    penerimaan = float(r["alokasi"].sum())

    # KPI 2-4 — level tagihan, filter periode tagihan dan kamar tagihan.
    bills = bill_table(df, scenario)
    if period:
        bills = bills[bills["periode_tagihan"] == period]
    if room:
        bills = bills[bills["kode_kamar"] == room]

    tunggakan = float(bills["tunggakan"].sum())

    eligible = bills.dropna(subset=["due", "lastpay"]).copy()
    eligible["days"] = (eligible["lastpay"].dt.normalize() - eligible["due"].dt.normalize()).dt.days
    n = len(eligible)
    on_time = float((eligible["days"] <= 0).mean()) if n else None
    late = eligible["days"] > 0
    avg_days = (
        float(eligible.loc[late, "days"].mean())
        if late.any()
        else (None if n == 0 else 0.0)
    )

    return {
        "skenario": scenario,
        "periode": period or "",
        "kamar": room or "",
        "penerimaan_sewa": penerimaan,
        "tunggakan_tercatat": tunggakan,
        "persen_tepat_waktu": on_time,
        "hari_keterlambatan_rata_rata": avg_days,
        "jumlah_tagihan_eligible": n,
        "jumlah_tagihan_telat": int(late.sum()),
    }


def monthly_receipts(df, scenario="tanpa_asumsi"):
    """Penerimaan sewa per bulan tanggal_pembayaran untuk deret waktu."""
    r = _scenario_rows(df, scenario).dropna(subset=["tanggal_pembayaran"])
    s = r.groupby(r["tanggal_pembayaran"].dt.strftime("%Y-%m"))["alokasi"].sum()
    return s.sort_index()


def main():
    default = Path(__file__).resolve().parents[1] / "data/processed/payments_clean.csv"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="?", type=Path, default=default)
    parser.add_argument("--skenario", choices=sorted(SCENARIOS), default="tanpa_asumsi")
    parser.add_argument("--periode", help="YYYY-MM")
    parser.add_argument("--kamar", help="kode kamar, mis. A1")
    args = parser.parse_args()
    kpis = compute_kpis(load_payments(args.csv), args.skenario, args.periode, args.kamar)
    for key, value in kpis.items():
        if isinstance(value, float):
            value = f"{value:,.2f}"
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
