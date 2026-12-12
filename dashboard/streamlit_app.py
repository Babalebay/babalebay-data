"""Prototipe dashboard KPI pembayaran Kos Babalebay (DS, Minggu 3).

Jalankan: streamlit run dashboard/streamlit_app.py
Filter dan definisi KPI mengikuti integrations/dashboard_contract.md.
"""

import sys
from pathlib import Path

import streamlit as st

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from src.payment_metrics import (  # noqa: E402
    SCENARIOS,
    bill_table,
    compute_kpis,
    load_payments,
    monthly_receipts,
)

CSV_PATH = REPO / "data" / "processed" / "payments_clean.csv"

st.set_page_config(page_title="KPI Pembayaran Babalebay", layout="wide")
st.title("Dashboard KPI pembayaran — Kos Babalebay")
st.caption(
    "Data historis privat DS. Jangan tampilkan rincian kamar dalam demo eksternal. "
    "Definisi metrik di `reports/kpi_definitions.md` dan "
    "kontrak FS: `integrations/dashboard_contract.md`."
)


@st.cache_data
def get_data():
    return load_payments(CSV_PATH)


df = get_data()

# --- Filter sesuai kontrak ---
with st.sidebar:
    st.header("Filter")
    skenario = st.segmented_control(
        "Skenario",
        options=list(SCENARIOS),
        format_func=lambda s: "Dengan asumsi" if s == "dengan_asumsi" else "Tanpa asumsi",
        default="tanpa_asumsi",
    )
    periode_options = (
        [""]
        + sorted(df["tanggal_pembayaran"].dt.strftime("%Y-%m").dropna().unique())
    )
    periode = st.selectbox(
        "Periode pembayaran (KPI 1)",
        periode_options,
        format_func=lambda p: "Semua" if p == "" else p,
    )
    kamar = st.selectbox(
        "Kamar",
        [""] + sorted(df["kode_kamar"].dropna().unique()),
        format_func=lambda k: "Semua" if k == "" else k,
    )

kpi = compute_kpis(df, skenario, periode or None, kamar or None)

# --- KPI cards ---
st.subheader("Empat KPI")
rp = lambda x: f"Rp {x:,.0f}".replace(",", ".")
with st.container(horizontal=True):
    st.metric("Penerimaan sewa", rp(kpi["penerimaan_sewa"]), border=True)
    st.metric("Tunggakan tercatat", rp(kpi["tunggakan_tercatat"]), border=True)
    tepat = (
        "—"
        if kpi["persen_tepat_waktu"] is None
        else f"{100 * kpi['persen_tepat_waktu']:.2f}%"
    )
    st.metric(
        "Tepat waktu",
        tepat,
        delta_description=f"{kpi['jumlah_tagihan_eligible']} tagihan eligible",
        border=True,
    )
    st.metric(
        "Rata-rata hari telat",
        f"{kpi['hari_keterlambatan_rata_rata']:.2f} hari",
        delta_description=f"{kpi['jumlah_tagihan_telat']} tagihan telat",
        border=True,
    )

# --- Grafik tren bulanan ---
st.subheader("Penerimaan sewa per bulan")
df_chart = df if not kamar else df[df["kode_kamar"] == kamar]
monthly = monthly_receipts(df_chart, skenario) / 1e6
st.line_chart(
    monthly.rename("Rp juta"),
    alt="Penerimaan sewa per bulan dalam Rp juta",
)
if periode:
    st.caption(f"Filter periode `{periode}` tidak diterapkan pada grafik tren (grafik menampilkan seluruh bulan).")

# --- Kamar dengan ketepatan waktu terendah ---
st.subheader("Kamar dengan ketepatan waktu terendah (min. 10 tagihan)")
bills = bill_table(df, skenario).dropna(subset=["due", "lastpay"]).copy()
if periode:
    bills = bills[bills["periode_tagihan"] == periode]
if kamar:
    bills = bills[bills["kode_kamar"] == kamar]
bills["days"] = (
    bills["lastpay"].dt.normalize() - bills["due"].dt.normalize()
).dt.days
room = (
    bills.groupby("kode_kamar")
    .agg(
        tagihan=("days", "size"),
        telat=("days", lambda x: int((x > 0).sum())),
        tepat_waktu=("days", lambda x: round(100 * (x <= 0).mean(), 1)),
    )
    .query("tagihan >= 10")
    .sort_values("tepat_waktu")
)
st.dataframe(room.head(15), width="stretch", alt="Kamar dengan ketepatan waktu terendah")
