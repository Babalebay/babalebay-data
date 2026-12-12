import unittest

import pandas as pd

from src.payment_metrics import bill_table, compute_kpis, load_payments, monthly_receipts


def payment(bill_id, room, paid, due, alokasi, tagihan, *,
            alokasi_status="teralokasi", due_status="excel", period="2025-01"):
    return {
        "id_tagihan": bill_id, "kode_kamar": room, "periode_tagihan": period,
        "tanggal_pembayaran": paid, "tanggal_jatuh_tempo": due,
        "nominal_alokasi_sewa": alokasi, "nominal_tagihan": tagihan,
        "status_alokasi_sewa": alokasi_status, "status_jatuh_tempo": due_status,
    }


def frame(rows):
    cols = list(rows[0])
    return pd.DataFrame(rows, columns=cols)


def finish(df):
    for col in ("tanggal_pembayaran", "tanggal_jatuh_tempo"):
        df[col] = pd.to_datetime(df[col], errors="coerce")
    for col in ("nominal_alokasi_sewa", "nominal_tagihan"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["alokasi"] = df["nominal_alokasi_sewa"].fillna(0)
    return df


class KpiTest(unittest.TestCase):
    def setUp(self):
        self.df = frame([
            # Lunas tepat waktu
            payment("B1", "A1", "2025-01-05", "2025-01-10", 500_000, 500_000),
            # Lunas telat 5 hari
            payment("B2", "A1", "2025-01-20", "2025-01-10", 500_000, 500_000),
            # Parsial: dua pembayaran untuk satu tagihan, lunas tanggal 8
            payment("B3", "A2", "2025-01-06", "2025-01-10", 300_000, 500_000),
            payment("B3", "A2", "2025-01-08", "2025-01-10", 200_000, ""),
            # Baris asumsi: hanya masuk skenario dengan_asumsi
            payment("B4", "A3", "2025-01-09", "2025-01-10", 700_000, 700_000,
                    alokasi_status="asumsi", due_status="asumsi"),
            # Tanpa tanggal bayar: keluar dari KPI 3-4, tetap di KPI 1
            payment("B5", "A1", "", "2025-01-10", 100_000, 100_000),
        ])
        for col in ("tanggal_pembayaran", "tanggal_jatuh_tempo"):
            self.df[col] = pd.to_datetime(self.df[col], errors="coerce")
        self.df["nominal_alokasi_sewa"] = pd.to_numeric(self.df["nominal_alokasi_sewa"])
        self.df["nominal_tagihan"] = pd.to_numeric(self.df["nominal_tagihan"], errors="coerce")
        self.df["alokasi"] = self.df["nominal_alokasi_sewa"].fillna(0)

    def test_penerimaan_counts_allocated_rows(self):
        kpi = compute_kpis(self.df, "tanpa_asumsi")
        self.assertEqual(kpi["penerimaan_sewa"], 1_600_000)
        kpi = compute_kpis(self.df, "dengan_asumsi")
        self.assertEqual(kpi["penerimaan_sewa"], 2_300_000)

    def test_on_time_uses_last_payment_per_bill(self):
        kpi = compute_kpis(self.df, "tanpa_asumsi")
        # B1 tepat, B2 telat, B3 lunas tgl 8 <= tgl 10, B5 tanpa tanggal keluar.
        self.assertEqual(kpi["jumlah_tagihan_eligible"], 3)
        self.assertAlmostEqual(kpi["persen_tepat_waktu"], 2 / 3)
        self.assertAlmostEqual(kpi["hari_keterlambatan_rata_rata"], 10.0)

    def test_asumsi_bill_only_counts_in_second_scenario(self):
        bills = bill_table(self.df, "tanpa_asumsi")
        self.assertNotIn("B4", bills.index)
        bills = bill_table(self.df, "dengan_asumsi")
        self.assertIn("B4", bills.index)

    def test_tunggakan_is_bill_level_remainder(self):
        kpi = compute_kpis(self.df, "dengan_asumsi")
        # Semua tagihan lunas persis; B5 tagihan 100rb tapi alokasi 100rb -> 0.
        self.assertEqual(kpi["tunggakan_tercatat"], 0.0)

    def test_period_and_room_filters(self):
        kpi = compute_kpis(self.df, "tanpa_asumsi", period="2025-01", room="A2")
        self.assertEqual(kpi["penerimaan_sewa"], 500_000)
        kpi = compute_kpis(self.df, "tanpa_asumsi", period="2024-12")
        self.assertEqual(kpi["penerimaan_sewa"], 0.0)

    def test_monthly_receipts_series(self):
        s = monthly_receipts(self.df, "tanpa_asumsi")
        self.assertEqual(s.loc["2025-01"], 1_500_000)

    def test_tunggakan_positive_for_partial_payment(self):
        df = finish(frame([
            payment("B1", "A1", "2025-01-05", "2025-01-10", 300_000, 800_000),
        ]))
        kpi = compute_kpis(df, "tanpa_asumsi")
        self.assertEqual(kpi["tunggakan_tercatat"], 500_000)

    def test_empty_eligible_returns_null_per_contract(self):
        kpi = compute_kpis(self.df, "tanpa_asumsi", period="1999-01")
        self.assertEqual(kpi["jumlah_tagihan_eligible"], 0)
        self.assertIsNone(kpi["persen_tepat_waktu"])
        self.assertIsNone(kpi["hari_keterlambatan_rata_rata"])

    def test_invalid_scenario_raises(self):
        with self.assertRaises(ValueError):
            compute_kpis(self.df, "sekenario_ngawur")

    def test_period_and_room_filter_bill_level_kpis(self):
        kpi = compute_kpis(self.df, "tanpa_asumsi", period="2025-01", room="A2")
        self.assertEqual(kpi["jumlah_tagihan_eligible"], 1)
        self.assertEqual(kpi["jumlah_tagihan_telat"], 0)
        kpi = compute_kpis(self.df, "tanpa_asumsi", room="A3")
        self.assertEqual(kpi["jumlah_tagihan_eligible"], 0)

    def test_empty_id_tagihan_does_not_form_bill(self):
        df = finish(frame([
            payment("", "A1", "2025-01-05", "2025-01-10", 100_000, 100_000),
            payment("B1", "A1", "2025-01-05", "2025-01-10", 100_000, 100_000),
        ]))
        bills = bill_table(df, "tanpa_asumsi")
        self.assertEqual(list(bills.index), ["B1"])

    def test_load_payments_parses_iso_csv(self):
        import io, tempfile, os
        csv_text = ("id_tagihan,kode_kamar,periode_tagihan,tanggal_pembayaran,tanggal_jatuh_tempo,"
                    "nominal_debit_asli,nominal_harga_asli,nominal_alokasi_sewa,nominal_tagihan,status_alokasi_sewa,status_jatuh_tempo\n"
                    "B1,A1,2025-01,2025-01-05,2025-01-10,500000,500000,500000,500000,teralokasi,excel\n")
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f:
            f.write(csv_text)
            path = f.name
        try:
            df = load_payments(path)
            self.assertEqual(str(df.loc[0, "tanggal_pembayaran"].date()), "2025-01-05")
        finally:
            os.unlink(path)


if __name__ == "__main__":
    unittest.main()
