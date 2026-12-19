"""Early Warning rule-based scorer — referensi champion untuk tim FS.

Menghitung flag risiko telat per kamar dari payments_clean.csv, dengan
definisi yang sama seperti notebooks/04_late_payment_risk.ipynb dan
reports/early_warning_spec.md.

Aturan (v1):
    flag = (n_hist >= 6 DAN on_time_rate_6m < 0.55) ATAU streak_telat_aktif >= 3

Semua fitur lag-1: histori tagihan eligible (sudah LUNAS, tgl_lunas ada)
dengan periode_tagihan < periode target. Cold-start: kamar dengan <6
periode selesai tidak di-flag oleh ot_rate (kecuali streak >= 3).

Cara pakai:
    .venv/bin/python scripts/early_warning_flags.py                 # periode terbaru
    .venv/bin/python scripts/early_warning_flags.py --periode 2025-12
    .venv/bin/python scripts/early_warning_flags.py --skenario tanpa_asumsi --json
"""

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from src.payment_metrics import load_payments, bill_table  # noqa: E402

OT_THRESHOLD = 0.55
STREAK_THRESHOLD = 3
HIST_WINDOW = 6


def room_features(hist: pd.DataFrame) -> dict:
    """Fitur early-warning untuk satu kamar dari baris histori (sudah diurutkan desc)."""
    hist = hist.sort_values("periode_tagihan", ascending=False)
    last6 = hist.head(HIST_WINDOW)
    n6 = len(last6)
    ot_rate = float((last6["lastpay"] <= last6["due"]).mean()) if n6 else None
    # streak telat beruntun dari tagihan terakhir ke belakang
    streak = 0
    for late in (hist["lastpay"] > hist["due"]).tolist():
        if not late:
            break
        streak += 1
    return {"n_hist_6m": n6, "on_time_rate_6m": ot_rate, "streak_telat_aktif": streak}


def score_period(bills: pd.DataFrame, periode: str) -> pd.DataFrame:
    """Flag early-warning untuk semua kamar yang punya tagihan eligible di `periode`."""
    target = bills[bills["periode_tagihan"].str[:7] == periode]
    rows = []
    for kode, grp in bills.groupby("kode_kamar"):
        cand = target[target["kode_kamar"] == kode]
        if cand.empty:
            continue
        hist = grp[grp["periode_tagihan"].str[:7] < periode]
        f = room_features(hist)
        ot_flag = f["n_hist_6m"] >= HIST_WINDOW and f["on_time_rate_6m"] is not None and f["on_time_rate_6m"] < OT_THRESHOLD
        streak_flag = f["streak_telat_aktif"] >= STREAK_THRESHOLD
        reasons = []
        if ot_flag:
            reasons.append(f"on_time_rate_6m={f['on_time_rate_6m']:.0%} < {OT_THRESHOLD:.0%}")
        if streak_flag:
            reasons.append(f"streak_telat_aktif={f['streak_telat_aktif']} >= {STREAK_THRESHOLD}")
        rows.append({
            "kode_kamar": kode,
            "periode": periode,
            "flag": bool(ot_flag or streak_flag),
            "n_hist_6m": f["n_hist_6m"],
            "on_time_rate_6m": f["on_time_rate_6m"],
            "streak_telat_aktif": f["streak_telat_aktif"],
            "alasan": "; ".join(reasons),
        })
    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="?", type=Path,
                        default=REPO / "data/processed/payments_clean.csv")
    parser.add_argument("--periode", help="YYYY-MM (default: periode tagihan terbaru)")
    parser.add_argument("--skenario", choices=["tanpa_asumsi", "dengan_asumsi"], default="dengan_asumsi")
    parser.add_argument("--json", action="store_true", help="output JSON")
    args = parser.parse_args()

    df = load_payments(args.csv)
    bills = bill_table(df, args.skenario).dropna(subset=["due", "lastpay"]).copy()
    periode = args.periode or bills["periode_tagihan"].str[:7].max()

    result = score_period(bills, periode)
    flagged = result[result["flag"]]

    if args.json:
        print(json.dumps({
            "periode": periode,
            "skenario": args.skenario,
            "total_kamar": len(result),
            "flagged": flagged.to_dict("records"),
        }, indent=2, default=str))
        return

    print(f"Periode {periode} | skenario {args.skenario} | {len(result)} kamar eligible")
    if flagged.empty:
        print("Tidak ada kamar yang di-flag.")
        return
    cols = ["kode_kamar", "on_time_rate_6m", "streak_telat_aktif", "n_hist_6m", "alasan"]
    print(flagged[cols].to_string(index=False))


if __name__ == "__main__":
    main()
