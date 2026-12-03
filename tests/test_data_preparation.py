from datetime import date
import unittest

from src.data_preparation import JULY_TAB, Ledger, clean_ledger, payment_dates, room_code


def receipt(number, paid_on, debit, *, sheet="SRC-001/46", period="2025-08"):
    return {
        "sheet": sheet, "block": "A", "row": number, "period": period, "no": "A1",
        "date": paid_on, "detail": "Kamar Kos #A1", "price": 500, "debit": debit,
        "note": "", "room_block": "a", "dd": 10,
    }


def run_cleaning(*rows):
    ledger = Ledger(list(rows), [], {}, {}, [JULY_TAB], {"a1"})
    return clean_ledger(ledger)


class PaymentMappingTest(unittest.TestCase):
    def test_historical_room_numbers_map_only_with_matching_source_and_block(self):
        row = receipt(24, date(2021, 12, 4), 500, sheet="SRC-001/1", period="2021-12")
        row["room_block"] = ""
        codes = {f"a{number}" for number in range(1, 21)} | {"d1"}
        for number in range(1, 20):
            with self.subTest(number=number):
                legacy = dict(row, no=number, detail=f"Kamar Kos #{number}-AC")
                self.assertEqual(room_code(legacy, codes), f"A{number}")

        legacy = dict(row, no=1, detail="Kamar Kos #1")
        self.assertEqual(room_code(dict(legacy, detail="Kamar Kos #D1"), codes), "D1")
        self.assertEqual(room_code(dict(legacy, room_block="d"), codes), "D1")
        for change in (
            {"sheet": "SRC-002/1"}, {"block": "N"}, {"period": "2023-12"},
            {"no": 2}, {"no": 20, "detail": "Kamar Kos #20"},
        ):
            with self.subTest(change=change):
                self.assertEqual(room_code(dict(legacy, **change), codes), "")

    def test_grouped_dates_keep_one_debit_and_no_daily_allocation(self):
        payments, _, _ = run_cleaning(receipt(63, "3+5/08/2025", 200))
        self.assertEqual(len(payments), 1)
        payment = payments[0]
        self.assertEqual(payment["nominal_debit_asli"], 200)
        self.assertEqual(payment["nominal_alokasi_sewa"], 200)
        self.assertEqual(payment["status_alokasi_sewa"], "teralokasi")
        self.assertEqual(payment["tanggal_pembayaran"], "")
        self.assertEqual(payment["tanggal_pembayaran_gabungan"], "2025-08-03|2025-08-05")
        self.assertEqual(payment["status_pencocokan_excel"], "parsial")
        self.assertEqual(payment["status_pembayaran"], "lunas")
        self.assertEqual(payment["tanggal_jatuh_tempo"], "2025-08-10")

    def test_two_receipts_for_one_bill_export_price_once(self):
        payments, _, _ = run_cleaning(
            receipt(63, date(2025, 8, 3), 200),
            receipt(64, date(2025, 8, 5), 300),
        )
        self.assertEqual(len(payments), 2)
        self.assertEqual([p["nominal_debit_asli"] for p in payments], [200, 300])
        self.assertEqual(sum(p["nominal_alokasi_sewa"] for p in payments), 500)
        self.assertEqual([p["nominal_tagihan"] for p in payments], [500, ""])
        self.assertEqual(len({p["id_tagihan"] for p in payments}), 1)
        self.assertTrue(all(p["status_pencocokan_excel"] == "lunas" for p in payments))

    def test_overlap_of_combined_and_single_debit_held_for_review(self):
        payments, review, stats = run_cleaning(
            receipt(63, "3+5/08/2025", 200),
            receipt(68, date(2025, 8, 5), 200, sheet="SRC-001/47", period="2025-09"),
        )
        self.assertEqual(payments, [])
        self.assertEqual(stats["kandidat_duplikat"], 2)
        self.assertEqual(sum(r["pemeriksaan"] == "kandidat_duplikat" for r in review), 2)

    def test_cross_month_receipt_keeps_approval_without_inventing_bill(self):
        payments, _, _ = run_cleaning(receipt(63, date(2025, 7, 31), 500))
        self.assertEqual(payments[0]["periode_tagihan"], "")
        self.assertEqual(payments[0]["nominal_debit_asli"], 500)
        self.assertEqual(payments[0]["nominal_alokasi_sewa"], "")
        self.assertEqual(payments[0]["status_alokasi_sewa"], "perlu_verifikasi")
        self.assertEqual(payments[0]["status_pencocokan_excel"], "tidak_diketahui")
        self.assertEqual(payments[0]["status_persetujuan"], "disetujui")

    def test_owner_confirmation_applies_to_the_two_books_without_resolving_allocations(self):
        for sheet, status in (("SRC-001/46", "lunas"), ("SRC-002/2", "lunas"), ("SRC-003/2", "")):
            with self.subTest(sheet=sheet):
                row = receipt(63, date(2025, 8, 5), 600, sheet=sheet)
                payments, _, _ = run_cleaning(row)
                payment, = payments
                self.assertEqual(payment["status_pelunasan_pemilik"], status)
                self.assertEqual(payment["status_pembayaran"], status or "tidak_diketahui")
                self.assertEqual(payment["status_alokasi_sewa"], "perlu_verifikasi")
                self.assertEqual(payment["nominal_alokasi_sewa"], "")
                self.assertEqual(payment["status_pencocokan_excel"], "tidak_diketahui")

    def test_reviewed_sheet_period_preserves_the_original_payment_date(self):
        for sheet, period, number, paid_on, due in (
            ("SRC-001/2", "2022-01", 39, date(2021, 12, 29), date(2022, 1, 1)),
            ("SRC-001/9", "2022-08", 25, date(2022, 7, 31), date(2022, 8, 1)),
            ("SRC-001/15", "2023-02", 53, date(2023, 1, 28), date(2023, 2, 1)),
            ("SRC-001/15", "2023-02", 60, date(2023, 1, 31), date(2023, 2, 1)),
            ("SRC-002/2", "2025-08", 121, date(2025, 9, 1), date(2025, 8, 30)),
        ):
            with self.subTest(sheet=sheet, number=number):
                row = dict(receipt(number, paid_on, 500, sheet=sheet, period=period), dd=due.day)
                payments, review, _ = run_cleaning(row)
                self.assertEqual(payments[0]["periode_tagihan"], period)
                self.assertEqual(payments[0]["tanggal_pembayaran"], paid_on.isoformat())
                self.assertEqual(payments[0]["tanggal_jatuh_tempo"], due.isoformat())
                self.assertEqual(payments[0]["status_pencocokan_excel"], "lunas")
                self.assertIn("periode_tagihan_dicocokkan_dengan_tab_pembanding",
                              {item["pemeriksaan"] for item in review})

                other = dict(row, sheet="SRC-001/46", period=paid_on.isoformat()[:7])
                duplicates, _, stats = run_cleaning(row, other)
                self.assertEqual(duplicates, [])
                self.assertEqual(stats["kandidat_duplikat"], 2)

    def test_may_reference_to_april_receipt_is_not_counted_as_a_second_rent_payment(self):
        april = receipt(59, date(2023, 5, 2), 1_400_000, sheet="SRC-001/17", period="2023-04")
        april.update(price=1_400_000, dd=30)
        may = receipt(59, date(2023, 5, 31), 1_400_000, sheet="SRC-001/18", period="2023-05")
        may.update(price=1_400_000, dd=30, note="payment april dipotong 1,4 di bln May")

        payments, _, _ = run_cleaning(april, may)

        self.assertEqual([p["nominal_alokasi_sewa"] for p in payments], [1_400_000, 0])
        self.assertEqual([p["periode_tagihan"] for p in payments], ["2023-04", ""])
        self.assertEqual([p["tanggal_jatuh_tempo"] for p in payments], ["2023-04-30", ""])
        self.assertEqual([p["status_alokasi_sewa"] for p in payments], ["teralokasi", "dikecualikan"])
        self.assertEqual(payments[1]["status_jatuh_tempo"], "tidak_berlaku")
        self.assertEqual(payments[1]["status_pencocokan_excel"], "tidak_berlaku")

    def test_assumed_rent_uses_existing_amount_and_flags_estimated_period(self):
        row = receipt(25, date(2021, 11, 30), 800_000, sheet="SRC-001/1", period="2021-12")
        row.update(price=800_000, dd=4)
        payments, _, _ = run_cleaning(row)
        payment, = payments
        self.assertEqual(payment["nominal_alokasi_sewa"], 800_000)
        self.assertEqual(payment["periode_tagihan"], "2021-12")
        self.assertEqual(payment["tanggal_jatuh_tempo"], "2021-12-04")
        self.assertEqual(payment["status_jatuh_tempo"], "asumsi")
        self.assertEqual(payment["status_alokasi_sewa"], "asumsi")
        self.assertEqual(payment["status_pencocokan_excel"], "asumsi")
        self.assertEqual(payment["status_pembayaran"], "lunas")

    def test_assumed_d5_transfer_allocates_only_half_of_november_dp(self):
        november = receipt(85, date(2024, 11, 27), 200_000, sheet="SRC-001/36", period="2024-11")
        november.update(no="D8", detail="Kamar Kos #D8", price=1_300_000, dd=8, note="DP 200K planning pindah 8 Dec")
        december = receipt(82, date(2024, 12, 8), 1_300_000, sheet="SRC-001/37", period="2024-12")
        december.update(no="D5", detail="Kamar Kos #D5", price=1_400_000, dd=8,
                        note="DP 200K di D8 27 Nov, rencana pindah dibatalkan")

        payments, review, _ = clean_ledger(Ledger([november, december], [], {}, {}, [JULY_TAB], {"d5", "d8"}))

        self.assertEqual([p["nominal_debit_asli"] for p in payments], [200_000, 1_300_000])
        self.assertEqual([p["nominal_alokasi_sewa"] for p in payments], [100_000, 1_300_000])
        self.assertEqual([p["id_tagihan"] for p in payments], ["SRC-001/37:A82"] * 2)
        self.assertEqual([p["status_pencocokan_excel"] for p in payments], ["asumsi"] * 2)
        self.assertEqual([p["kode_kamar"] for p in payments], ["D5"] * 2)
        self.assertIn("separuh_dp_diasumsikan_untuk_sewa_d5", {r["pemeriksaan"] for r in review})

    def test_assumed_d3_repeated_dp_and_refund_are_counted_once(self):
        may = receipt(113, date(2025, 5, 29), 500_000, sheet="SRC-001/42", period="2025-05")
        may.update(no="D3", detail="Kamar Kos #D3", price=1_400_000, dd=None)
        june = receipt(113, "3, (19 & 30) Jun", 2_700_000, sheet="SRC-001/43", period="2025-06")
        june.update(no="D3", detail="Kamar Kos #D3", price=1_400_000, dd="5 30",
                    note="dp nya di bln may 500rb", deposit_refund=900_000)

        payments, review, stats = clean_ledger(Ledger([may, june], [], {}, {}, [JULY_TAB], {"d3"}))

        self.assertEqual([p["nominal_debit_asli"] for p in payments], [500_000, 2_700_000, ""])
        self.assertEqual([p["nominal_alokasi_sewa"] for p in payments], [500_000, 200_000, 1_100_000])
        self.assertEqual([p["nominal_tagihan"] for p in payments], [700_000, "", 1_100_000])
        self.assertEqual([p["status_pencocokan_excel"] for p in payments], ["asumsi"] * 3)
        self.assertEqual(payments[2]["tanggal_pembayaran_gabungan"], "2025-06-19|2025-06-30")
        self.assertEqual(stats["baris_ditahan"], 0)
        self.assertIn("dp_mei_tercatat_ulang_di_debit_juni", {r["pemeriksaan"] for r in review})

    def test_reconciled_net_bills_keep_listed_price_and_original_debit(self):
        for sheet, number, paid_on, debit, reason in (
            ("SRC-001/14", 38, date(2023, 1, 8), 900_000, "tagihan_bersih_setelah_refund_berhenti"),
            ("SRC-001/34", 26, date(2024, 9, 29), 1_000_000, "tagihan_bersih_setelah_saldo_lebih"),
        ):
            with self.subTest(sheet=sheet, number=number):
                row = receipt(number, paid_on, debit, sheet=sheet, period=paid_on.isoformat()[:7])
                row.update(price=1_200_000, dd=paid_on.day)

                payments, review, _ = run_cleaning(row)

                payment, = payments
                self.assertEqual(payment["nominal_tagihan"], debit)
                self.assertEqual(payment["nominal_harga_asli"], 1_200_000)
                self.assertEqual(payment["nominal_debit_asli"], debit)
                self.assertEqual(payment["nominal_alokasi_sewa"], debit)
                self.assertEqual(payment["status_alokasi_sewa"], "asumsi")
                self.assertEqual(payment["status_pembayaran"], "lunas")
                reasons = {item["pemeriksaan"] for item in review}
                self.assertIn(reason, reasons)
                self.assertNotIn("selisih_tagihan_perlu_verifikasi", reasons)

    def test_corrected_payment_year_keeps_bill_assumption_and_detects_duplicates(self):
        row = receipt(34, date(2024, 12, 31), 1_200_000, sheet="SRC-001/25", period="2023-12")
        row.update(price=1_200_000, dd=27)

        payments, review, _ = run_cleaning(row)

        payment, = payments
        self.assertEqual(payment["tanggal_pembayaran"], "2023-12-31")
        self.assertEqual(payment["tanggal_jatuh_tempo"], "2023-12-27")
        self.assertEqual(payment["status_alokasi_sewa"], "asumsi")
        self.assertEqual(payment["status_jatuh_tempo"], "asumsi")
        self.assertIn("tahun_tanggal_pembayaran_dikoreksi", {r["pemeriksaan"] for r in review})

        duplicate = dict(row, sheet="SRC-001/26", row=100, date=date(2023, 12, 31))
        payments, _, stats = run_cleaning(row, duplicate)
        self.assertEqual(payments, [])
        self.assertEqual(stats["kandidat_duplikat"], 2)
        with self.assertRaisesRegex(ValueError, "SRC-001/25 A34"):
            run_cleaning(dict(row, date=date(2024, 12, 30)))

    def test_a4_preserves_september_invoice_when_releasing_august_rent(self):
        august = receipt(27, date(2023, 8, 29), 900_000, sheet="SRC-001/21", period="2023-08")
        september = receipt(27, date(2023, 9, 2), 500_000, sheet="SRC-001/22", period="2023-09")
        for row in (august, september):
            row.update(no="A4", detail="Kamar Kos #A4", price=800_000, dd=3)
        august["note"] = "+ 400, smp tgl 27, DP 300 tgl 3 isi"
        ledger = Ledger([august, september], [], {}, {}, [JULY_TAB], {"a4"})

        payments, review, _ = clean_ledger(ledger)

        self.assertEqual([p["nominal_debit_asli"] for p in payments], [900_000, "", 500_000])
        self.assertEqual([p["nominal_harga_asli"] for p in payments], [800_000, "", 800_000])
        self.assertEqual([p["dd_asli"] for p in payments], [3, "", 3])
        self.assertEqual([p["nominal_alokasi_sewa"] for p in payments], [300_000, 400_000, 500_000])
        self.assertEqual([p["nominal_tagihan"] for p in payments], [800_000, 400_000, ""])
        self.assertEqual([p["periode_tagihan"] for p in payments], ["2023-09", "2023-08", "2023-09"])
        self.assertEqual([p["tanggal_jatuh_tempo"] for p in payments], ["2023-09-03", "2023-08-27", "2023-09-03"])
        self.assertEqual([p["status_jatuh_tempo"] for p in payments], ["excel", "asumsi", "excel"])
        self.assertEqual([p["id_tagihan"] for p in payments],
                         ["SRC-001/21:A27", "SRC-001/21:A27-2023-08", "SRC-001/21:A27"])
        self.assertTrue(all(p["status_pencocokan_excel"] == "lunas" for p in payments))
        self.assertNotIn("bagian_debit_belum_teralokasi", {item["pemeriksaan"] for item in review})

    def test_d13_splits_april_balance_and_may_rent_without_repeating_the_debit(self):
        april = receipt(90, date(2025, 4, 30), 1_200_134, sheet="SRC-001/41", period="2025-04")
        april.update(no="D13", detail="Kamar Kos #D13", price=1_400_000, dd=30,
                     note="sisanya tgl 4, 200rb")
        may = receipt(123, "4 May + 30 May", 1_605_534, sheet="SRC-001/42", period="2025-05")
        may.update(no="D13", detail="Kamar Kos #D13", price=1_400_000, dd=30,
                   note="kurangn kamar + air")
        ledger = Ledger([april, may], [], {}, {}, [JULY_TAB], {"d13"})

        payments, review, _ = clean_ledger(ledger)

        self.assertEqual([p["nominal_debit_asli"] for p in payments], [1_200_134, 1_605_534, ""])
        self.assertEqual([p["nominal_alokasi_sewa"] for p in payments], [1_200_000, 200_000, 1_400_000])
        self.assertEqual([p["periode_tagihan"] for p in payments], ["2025-04", "2025-04", "2025-05"])
        self.assertEqual([p["tanggal_pembayaran"] for p in payments], ["2025-04-30", "2025-05-04", "2025-05-30"])
        self.assertEqual([p["nominal_tagihan"] for p in payments], [1_400_000, "", 1_400_000])
        self.assertEqual(payments[0]["id_tagihan"], payments[1]["id_tagihan"])
        self.assertNotEqual(payments[1]["id_tagihan"], payments[2]["id_tagihan"])
        self.assertTrue(all(p["status_pencocokan_excel"] == "lunas" for p in payments))
        self.assertIn("bagian_debit_belum_teralokasi", {item["pemeriksaan"] for item in review})

        duplicate = dict(may, row=124, date=date(2025, 5, 30), note="")
        ledger.records.append(duplicate)
        payments, _, stats = clean_ledger(ledger)
        self.assertEqual(len(payments), 1)
        self.assertEqual(payments[0]["status_alokasi_sewa"], "perlu_verifikasi")
        self.assertEqual(stats["kandidat_duplikat"], 2)

    def test_reviewed_cross_month_receipts_are_applied_to_the_documented_bills(self):
        cases = (
            ("SRC-001/36", 62, "C13", date(2024, 11, 26), 700_000, 1_500_000, 5),
            ("SRC-001/37", 62, "C13", date(2024, 12, 7), 1_000_000, 1_500_000, 7),
            ("SRC-001/37", 66, "C17", date(2024, 12, 29), 1_300_000, 1_500_000, 29),
            ("SRC-001/37", 83, "D6", date(2024, 12, 22), 1_350_000, 1_300_000, 19),
            ("SRC-001/38", 66, "C17", date(2025, 1, 2), 200_000, 1_500_000, 29),
            ("SRC-001/38", 83, "D6", date(2025, 1, 22), 1_250_000, 1_300_000, 19),
            ("SRC-002/4", 132, "D14", date(2025, 10, 17), 700_000, 1_400_000, 5),
            ("SRC-002/5", 132, "D14", date(2025, 11, 5), 900_000, 1_400_000, 3),
        )
        rows = []
        for sheet, number, room, paid_on, debit, price, dd in cases:
            row = receipt(number, paid_on, debit, sheet=sheet, period=paid_on.isoformat()[:7])
            rows.append(dict(row, no=room, detail=f"Kamar Kos #{room}", price=price, dd=dd))
        ledger = Ledger(rows, [], {}, {}, [JULY_TAB], {"c13", "c17", "d6", "d14"})
        payments, review, _ = clean_ledger(ledger)

        self.assertEqual([(p["kode_kamar"], p["periode_tagihan"], p["nominal_alokasi_sewa"]) for p in payments], [
            ("C13", "2024-12", 700_000), ("C13", "2024-12", 800_000),
            ("C17", "2024-12", 1_300_000), ("D6", "2024-12", 1_300_000),
            ("D6", "2025-01", 50_000), ("C17", "2024-12", 200_000), ("D6", "2025-01", 1_250_000),
            ("D14", "2025-11", 500_000), ("D14", "2025-11", 900_000),
        ])
        self.assertTrue(all(p["status_pencocokan_excel"] == "lunas" for p in payments))
        self.assertEqual(len({p["id_tagihan"] for p in payments}), 5)
        self.assertEqual(sum(p["nominal_tagihan"] != "" for p in payments), 5)
        self.assertEqual(payments[4]["tanggal_pembayaran"], "2024-12-22")
        self.assertEqual(payments[4]["id_tagihan"], payments[6]["id_tagihan"])
        self.assertEqual(payments[5]["tanggal_jatuh_tempo"], "2024-12-29")
        october_dp, november_receipt = payments[-2:]
        self.assertEqual(october_dp["id_tagihan"], november_receipt["id_tagihan"])
        self.assertEqual(october_dp["nominal_tagihan"], 1_400_000)
        self.assertEqual(november_receipt["nominal_tagihan"], "")
        self.assertEqual(october_dp["tanggal_pembayaran"], "2025-10-17")
        self.assertEqual(november_receipt["tanggal_jatuh_tempo"], "2025-11-03")
        self.assertIn("deposit_dipisahkan_berdasarkan_bukti_excel", {r["pemeriksaan"] for r in review})

    def test_reviewed_extensions_preserve_receipt_totals_and_separate_bills(self):
        february = receipt(32, date(2023, 2, 21), 1_000_000, sheet="SRC-001/15", period="2023-02")
        may = receipt(52, "21,30/05/2024", 1_000_000, sheet="SRC-001/30", period="2024-05")
        june = receipt(52, "", 1_500_000, sheet="SRC-001/31", period="2024-06")
        payments, review, _ = run_cleaning(
            dict(february, price=800_000), dict(may, price=1_300_000), dict(june, price=1_300_000),
        )
        self.assertEqual([(p["periode_tagihan"], p["tanggal_pembayaran"], p["nominal_alokasi_sewa"],
                           p["nominal_tagihan"]) for p in payments], [
            ("2023-02", "2023-02-21", 800_000, 800_000),
            ("2023-02", "2023-02-21", 200_000, 200_000),
            ("2024-05", "2024-05-21", 500_000, 500_000),
            ("2024-06", "2024-05-30", 500_000, 500_000),
        ])
        self.assertEqual([p["nominal_debit_asli"] for p in payments], [1_000_000, "", 1_000_000, ""])
        self.assertEqual(len({p["id_tagihan"] for p in payments}), 4)
        self.assertTrue(all(p["status_pencocokan_excel"] == "lunas" for p in payments))
        self.assertEqual(sum(r["pemeriksaan"] == "sewa_dibagi_berdasarkan_perpanjangan" for r in review), 2)

    def test_october_a1_receipt_covers_extension_and_november_rent(self):
        october = receipt(24, date(2022, 10, 30), 1_000_000, sheet="SRC-001/11", period="2022-10")
        november = receipt(24, "closed - 30oct", 0, sheet="SRC-001/12", period="2022-11")
        october.update(price=800_000, dd=30, note="extend 25 ~ 30")
        november.update(price=800_000, dd=5, note="advance pembayaran di bulan october")

        payments, _, _ = run_cleaning(october, november)

        self.assertEqual([(p["periode_tagihan"], p["nominal_alokasi_sewa"], p["nominal_tagihan"],
                           p["tanggal_jatuh_tempo"], p["status_pencocokan_excel"]) for p in payments], [
            ("2022-11", 800_000, 800_000, "2022-11-05", "lunas"),
            ("2022-10", 200_000, 200_000, "2022-10-30", "lunas"),
        ])
        self.assertEqual({p["sumber_lembar"] for p in payments}, {"SRC-001/11"})
        self.assertEqual([p["nominal_debit_asli"] for p in payments], [1_000_000, ""])
        self.assertEqual({p["tanggal_pembayaran"] for p in payments}, {"2022-10-30"})
        self.assertEqual(len({p["id_tagihan"] for p in payments}), 2)

    def test_reviewed_rate_can_be_combined_with_a_deposit_adjustment(self):
        row = receipt(84, date(2024, 12, 15), 900_000, sheet="SRC-001/37", period="2024-12")
        row.update(price=1_400_000, dd=15, note="New 1/2 bulan sampai tgl 01 di Jan")
        payments, review, _ = run_cleaning(row)
        self.assertEqual(payments[0]["periode_tagihan"], "2024-12")
        self.assertEqual(payments[0]["nominal_alokasi_sewa"], 700_000)
        self.assertEqual(payments[0]["nominal_tagihan"], 700_000)
        self.assertEqual(payments[0]["status_pencocokan_excel"], "lunas")
        self.assertIn("tarif_setengah_bulan_berdasarkan_keterangan", {r["pemeriksaan"] for r in review})
        self.assertIn("deposit_dipisahkan_berdasarkan_bukti_excel", {r["pemeriksaan"] for r in review})
        with self.assertRaisesRegex(ValueError, "SRC-001/37 A84"):
            run_cleaning(dict(row, debit=899_999))

    def test_reviewed_qris_and_deposit_amounts_only_apply_to_listed_rows(self):
        for sheet, number, unreviewed, period, extra, reason in (
            ("SRC-001/40", 30, 27, "2025-03", 71, "kode_unik_qris_dipisahkan"),
            ("SRC-001/40", 45, 28, "2025-03", 221, "kode_unik_qris_dipisahkan"),
            ("SRC-001/42", 87, 88, "2025-05", 86, "kode_unik_qris_dipisahkan"),
            ("SRC-001/15", 29, 30, "2023-02", 200_000, "dp_batal_dipisahkan_berdasarkan_keterangan"),
            ("SRC-001/25", 35, 36, "2023-12", 200_000, "deposit_dipisahkan_berdasarkan_bukti_excel"),
            ("SRC-001/32", 34, 35, "2024-07", 200_000, "deposit_dipisahkan_berdasarkan_komentar_excel"),
            ("SRC-001/35", 61, 64, "2024-10", 200_000, "refund_dicatat_terpisah_berdasarkan_catatan_excel"),
            ("SRC-001/35", 65, 66, "2024-10", 200_000, "deposit_dipisahkan_berdasarkan_bukti_excel"),
            ("SRC-001/36", 31, 32, "2024-11", 200_000, "deposit_dipisahkan_berdasarkan_bukti_excel"),
            ("SRC-001/38", 33, 34, "2025-01", 200_000, "refund_dicatat_terpisah_berdasarkan_catatan_excel"),
            ("SRC-001/39", 53, 55, "2025-02", 200_000, "deposit_dipisahkan_berdasarkan_bukti_excel"),
            ("SRC-001/40", 60, 61, "2025-03", 200_000, "refund_dicatat_terpisah_berdasarkan_catatan_excel"),
            ("SRC-001/42", 118, 120, "2025-05", 200_000, "deposit_dipisahkan_berdasarkan_bukti_excel"),
            ("SRC-001/45", 104, 105, "2025-07", 314, "kode_unik_qris_dipisahkan"),
            ("SRC-002/3", 81, 82, "2025-09", 71, "kode_unik_qris_dipisahkan"),
            ("SRC-002/3", 92, 93, "2025-09", 200_000, "deposit_dipisahkan_berdasarkan_bukti_excel"),
            ("SRC-002/3", 100, 93, "2025-09", 200_000, "deposit_dipisahkan_berdasarkan_bukti_excel"),
            ("SRC-002/4", 95, 94, "2025-10", 86, "kode_unik_qris_dipisahkan"),
            ("SRC-002/4", 134, 129, "2025-10", 200_000, "deposit_dipisahkan_berdasarkan_bukti_excel"),
            ("SRC-002/6", 81, 82, "2025-12", 71, "kode_unik_qris_dipisahkan"),
        ):
            with self.subTest(sheet=sheet, number=number):
                row = receipt(number, f"15+20/{period[5:]}/{period[:4]}", 1_500_000 + extra, sheet=sheet, period=period)
                row["price"] = 1_500_000
                payments, review, _ = run_cleaning(row)
                self.assertEqual(payments[0]["nominal_alokasi_sewa"], 1_500_000)
                self.assertEqual(payments[0]["status_pencocokan_excel"], "lunas")
                self.assertIn(reason, {r["pemeriksaan"] for r in review})

                payments, _, _ = run_cleaning(dict(row, row=unreviewed))
                self.assertEqual(payments[0]["nominal_debit_asli"], 1_500_000 + extra)
                self.assertEqual(payments[0]["nominal_alokasi_sewa"], "")
                self.assertEqual(payments[0]["status_pencocokan_excel"], "tidak_diketahui")

    def test_grouped_debit_above_price_does_not_become_partial(self):
        payments, review, _ = run_cleaning(receipt(63, "3+5/08/2025", 600))
        self.assertEqual(payments[0]["status_pencocokan_excel"], "tidak_diketahui")
        self.assertEqual(payments[0]["nominal_debit_asli"], 600)
        self.assertEqual(payments[0]["nominal_alokasi_sewa"], "")
        self.assertEqual(payments[0]["status_alokasi_sewa"], "perlu_verifikasi")
        self.assertIn("selisih_tagihan_perlu_verifikasi", {row["pemeriksaan"] for row in review})

    def test_excel_deposit_is_removed_only_for_the_two_reviewed_rows(self):
        for number, expected_amount, expected_status in (
            (59, 500, "lunas"), (60, 500, "lunas"), (61, "", "tidak_diketahui"),
        ):
            with self.subTest(number=number):
                row = receipt(number, "3+5/12/2024", 200_500, sheet="SRC-001/37", period="2024-12")
                row.update(deposit_date=date(2024, 12, 5), deposit_amount=200_000, air_amounts=(0, 0))
                payments, _, _ = run_cleaning(row)
                self.assertEqual(len(payments), 1)
                self.assertEqual(payments[0]["nominal_debit_asli"], 200_500)
                self.assertEqual(payments[0]["nominal_alokasi_sewa"], expected_amount)
                self.assertEqual(payments[0]["status_pencocokan_excel"], expected_status)
                self.assertEqual(payments[0]["tanggal_pembayaran_gabungan"], "2024-12-03|2024-12-05")

    def test_excel_deposit_requires_a_matching_payment_date(self):
        row = receipt(59, "3+5/12/2024", 200_500, sheet="SRC-001/37", period="2024-12")
        row.update(deposit_date=date(2024, 12, 6), deposit_amount=200_000, air_amounts=(0, 0))
        with self.assertRaisesRegex(ValueError, "SRC-001/37 A59"):
            run_cleaning(row)

    def test_december_row_79_removes_only_the_documented_deposit(self):
        row = receipt(79, "25+29/12/2024", 200_500, sheet="SRC-001/37", period="2024-12")
        payments, review, _ = run_cleaning(row)
        self.assertEqual(len(payments), 1)
        self.assertEqual(payments[0]["nominal_alokasi_sewa"], 500)
        self.assertEqual(payments[0]["status_pencocokan_excel"], "lunas")
        self.assertEqual(payments[0]["tanggal_pembayaran_gabungan"], "2024-12-25|2024-12-29")
        self.assertIn("deposit_dipisahkan_berdasarkan_komentar_excel", {r["pemeriksaan"] for r in review})
        self.assertIn("catatan_k79_dicatat_di_luar_sewa_sesuai_asumsi_bagus", {r["pemeriksaan"] for r in review})

        payments, _, _ = run_cleaning(dict(row, row=80))
        self.assertEqual(payments[0]["nominal_debit_asli"], 200_500)
        self.assertEqual(payments[0]["nominal_alokasi_sewa"], "")
        self.assertEqual(payments[0]["status_pencocokan_excel"], "tidak_diketahui")

    def test_confirmed_qris_codes_reduce_only_the_reviewed_debits(self):
        for sheet, period, number, extra, expected, status in (
            ("SRC-001/40", "2025-03", 26, 31, 500, "lunas"),
            ("SRC-001/41", "2025-04", 26, 31, 500, "lunas"),
            ("SRC-001/41", "2025-04", 86, 188, 500, "lunas"),
            ("SRC-001/41", "2025-04", 87, 104, 500, "lunas"),
            ("SRC-001/41", "2025-04", 88, 188, "", "tidak_diketahui"),
        ):
            with self.subTest(sheet=sheet, number=number):
                year, month = period.split("-")
                row = receipt(number, f"3+5/{month}/{year}", 500 + extra, sheet=sheet, period=period)
                payments, review, _ = run_cleaning(row)
                self.assertEqual(len(payments), 1)
                self.assertEqual(payments[0]["nominal_debit_asli"], 500 + extra)
                self.assertEqual(payments[0]["nominal_alokasi_sewa"], expected)
                self.assertEqual(payments[0]["status_pencocokan_excel"], status)
                self.assertEqual(payments[0]["tanggal_pembayaran_gabungan"], f"{period}-03|{period}-05")
                self.assertEqual(any(r["pemeriksaan"] == "kode_unik_qris_dipisahkan" for r in review),
                                 status == "lunas")

    def test_confirmed_qris_code_requires_exact_difference(self):
        row = receipt(86, "3+5/04/2025", 594, sheet="SRC-001/41", period="2025-04")
        with self.assertRaisesRegex(ValueError, "SRC-001/41 A86"):
            run_cleaning(row)

    def test_reviewed_late_fee_releases_only_the_documented_room_rent(self):
        row = receipt(95, date(2025, 9, 9), 1_800_000, sheet="SRC-002/3", period="2025-09")
        row.update(price=1_500_000, dd=12, note="Denda 300rb telat 1 minggu")
        payments, review, _ = run_cleaning(row)
        self.assertEqual(len(payments), 1)
        self.assertEqual(payments[0]["nominal_alokasi_sewa"], 1_500_000)
        self.assertEqual(payments[0]["status_pencocokan_excel"], "lunas")
        self.assertEqual(payments[0]["tanggal_jatuh_tempo"], "2025-09-06")
        self.assertEqual(payments[0]["status_jatuh_tempo"], "asumsi")
        self.assertEqual({r["pemeriksaan"] for r in review},
                         {"denda_dipisahkan_berdasarkan_keterangan", "dd_perlu_verifikasi", "jatuh_tempo_asumsi"})
        self.assertEqual(run_cleaning(dict(row, row=96))[0], [])
        self.assertEqual(run_cleaning(dict(row, note=row["note"] + " dan air"))[0], [])
        with self.assertRaisesRegex(ValueError, "SRC-002/3 A95"):
            run_cleaning(dict(row, debit=1_800_001))

    def test_c11_uses_assumed_move_in_due_date_and_recorded_november_due_date(self):
        october = receipt(101, date(2025, 10, 13), 1_700_000, sheet="SRC-002/4", period="2025-10")
        november = receipt(101, date(2025, 11, 6), 1_500_000, sheet="SRC-002/5", period="2025-11")
        october.update(price=1_500_000, dd=6, note="New tgl 13/10/25")
        november.update(price=1_500_000, dd=6)

        payments, review, _ = run_cleaning(october, november)

        self.assertEqual([(p["periode_tagihan"], p["nominal_alokasi_sewa"], p["status_pencocokan_excel"],
                           p["tanggal_jatuh_tempo"]) for p in payments], [
            ("2025-10", 1_500_000, "lunas", "2025-10-13"),
            ("2025-11", 1_500_000, "lunas", "2025-11-06"),
        ])
        self.assertEqual([p["status_jatuh_tempo"] for p in payments], ["asumsi", "excel"])
        self.assertEqual({(r["sumber_lembar"], r["pemeriksaan"]) for r in review}, {
            ("SRC-002/4", "deposit_dipisahkan_berdasarkan_bukti_excel"),
            ("SRC-002/4", "dd_perlu_verifikasi"),
            ("SRC-002/4", "jatuh_tempo_asumsi"),
        })

    def test_d2_october_deposit_is_removed_once_from_combined_payment(self):
        row = receipt(52, "26 + 3/09/2024", 1_600_000, sheet="SRC-001/35", period="2024-10")
        row.update(price=1_400_000, dd=3, note="DP di tgl 26 Sept + 3 Oct")

        payments, review, _ = run_cleaning(row)

        payment, = payments
        self.assertEqual(payment["periode_tagihan"], "2024-10")
        self.assertEqual(payment["nominal_tagihan"], 1_400_000)
        self.assertEqual(payment["nominal_alokasi_sewa"], 1_400_000)
        self.assertEqual(payment["status_pencocokan_excel"], "lunas")
        self.assertEqual(payment["tanggal_pembayaran"], "")
        self.assertEqual(payment["tanggal_pembayaran_gabungan"], "2024-09-03|2024-09-26")
        self.assertIn("deposit_dipisahkan_berdasarkan_komentar_excel", {r["pemeriksaan"] for r in review})

    def test_assumed_water_payment_is_removed_only_for_the_reviewed_row(self):
        row = receipt(67, "18+28/11/2024", 100_500, sheet="SRC-001/36", period="2024-11")
        payments, review, _ = run_cleaning(row)
        self.assertEqual(len(payments), 1)
        self.assertEqual(payments[0]["nominal_alokasi_sewa"], 500)
        self.assertEqual(payments[0]["status_pencocokan_excel"], "lunas")
        self.assertEqual(payments[0]["tanggal_pembayaran_gabungan"], "2024-11-18|2024-11-28")
        self.assertIn("air_dipisahkan_sesuai_asumsi_bagus", {r["pemeriksaan"] for r in review})

        payments, _, _ = run_cleaning(dict(row, row=68))
        self.assertEqual(payments[0]["nominal_debit_asli"], 100_500)
        self.assertEqual(payments[0]["nominal_alokasi_sewa"], "")
        self.assertEqual(payments[0]["status_pencocokan_excel"], "tidak_diketahui")

    def test_september_room_change_separates_two_receipts_and_bills(self):
        row = receipt(53, "2+29/09/2024", 2_900_000, sheet="SRC-001/34", period="2024-09")
        row.update(price=1_400_000, dd=29)
        payments, review, _ = run_cleaning(row)
        previous, current = payments
        self.assertEqual([p["nominal_debit_asli"] for p in payments], [2_900_000, ""])
        self.assertEqual(previous["nominal_alokasi_sewa"], 1_300_000)
        self.assertEqual(previous["tanggal_pembayaran"], "2024-09-02")
        self.assertEqual(previous["nominal_tagihan"], 1_300_000)
        self.assertEqual(previous["periode_tagihan"], "2024-09")
        self.assertEqual(previous["tanggal_jatuh_tempo"], "2024-09-01")
        self.assertEqual(previous["status_jatuh_tempo"], "asumsi")
        self.assertEqual(previous["id_tagihan"], "SRC-001/34:A53-lama")
        self.assertEqual(previous["status_pencocokan_excel"], "lunas")
        self.assertEqual(current["nominal_alokasi_sewa"], 1_400_000)
        self.assertEqual(current["tanggal_pembayaran"], "2024-09-29")
        self.assertEqual(current["nominal_tagihan"], 1_400_000)
        self.assertEqual(current["tanggal_jatuh_tempo"], "2024-09-29")
        self.assertEqual(current["id_tagihan"], "SRC-001/34:A53")
        self.assertEqual(current["status_pencocokan_excel"], "lunas")
        self.assertEqual([p["tanggal_pembayaran_gabungan"] for p in payments], ["", ""])
        reasons = {r["pemeriksaan"] for r in review}
        self.assertIn("tagihan_penghuni_lama_diasumsikan_sesuai_arahan_bagus", reasons)
        self.assertIn("refund_penghuni_lama_diasumsikan_sesuai_arahan_bagus", reasons)
        self.assertIn("potongan_refund_dicatat_sesuai_asumsi_bagus", reasons)

    def test_april_room_change_matches_two_april_bills_with_their_own_due_dates(self):
        row = receipt(55, "01,29/04/2024", 2_800_000, sheet="SRC-001/29", period="2024-04")
        row.update(price=1_300_000, dd="1 + 29")
        payments, review, _ = run_cleaning(row)
        self.assertEqual([p["nominal_alokasi_sewa"] for p in payments], [1_300_000, 1_300_000])
        self.assertEqual([p["nominal_tagihan"] for p in payments], [1_300_000, 1_300_000])
        self.assertEqual([p["periode_tagihan"] for p in payments], ["2024-04", "2024-04"])
        self.assertEqual([p["tanggal_pembayaran"] for p in payments], ["2024-04-01", "2024-04-29"])
        self.assertEqual([p["tanggal_jatuh_tempo"] for p in payments], ["2024-04-01", "2024-04-29"])
        self.assertEqual([p["id_tagihan"] for p in payments], ["SRC-001/29:A55-lama", "SRC-001/29:A55"])
        self.assertEqual([p["status_pencocokan_excel"] for p in payments], ["lunas", "lunas"])
        self.assertEqual([r["pemeriksaan"] for r in review], ["debit_dipisah_per_penghuni"])

    def test_january_deposit_is_removed_without_replacing_either_payment_date(self):
        row = receipt(31, "25+28/01/2025", 1_500_000, sheet="SRC-001/38", period="2025-01")
        row.update(price=1_300_000, note="Refund 150K. Cash 1,3 jt")
        payments, review, _ = run_cleaning(row)
        payment, = payments
        self.assertEqual(payment["nominal_alokasi_sewa"], 1_300_000)
        self.assertEqual(payment["status_pencocokan_excel"], "lunas")
        self.assertEqual(payment["tanggal_pembayaran"], "")
        self.assertEqual(payment["tanggal_pembayaran_gabungan"], "2025-01-25|2025-01-28")
        self.assertEqual({r["pemeriksaan"] for r in review}, {
            "tanggal_gabungan_satu_debit", "deposit_dipisahkan_berdasarkan_catatan_kas",
        })

    def test_may_deposit_and_refund_are_kept_separate_from_rent(self):
        row = receipt(32, "04 + 06/05/2024", 1_400_000, sheet="SRC-001/30", period="2024-05")
        row.update(price=1_200_000, dd=4)
        payments, review, _ = run_cleaning(row)
        payment, = payments
        self.assertEqual(payment["nominal_alokasi_sewa"], 1_200_000)
        self.assertEqual(payment["status_pencocokan_excel"], "lunas")
        self.assertEqual(payment["tanggal_pembayaran_gabungan"], "2024-05-04|2024-05-06")
        self.assertEqual({r["pemeriksaan"] for r in review}, {
            "tanggal_gabungan_satu_debit", "deposit_dipisahkan_berdasarkan_tanggal_masuk",
            "refund_dicatat_terpisah_berdasarkan_catatan_excel",
        })

    def test_july_a9_rent_is_released_after_separating_deposit_and_refund(self):
        row = receipt(32, date(2024, 7, 4), 1_400_000, sheet="SRC-001/32", period="2024-07")
        row.update(price=1_200_000, dd=4, note="Refound Deposit penghuni sebelumnya")
        payments, review, _ = run_cleaning(row)
        payment, = payments
        self.assertEqual(payment["nominal_alokasi_sewa"], 1_200_000)
        self.assertEqual(payment["status_pencocokan_excel"], "lunas")
        self.assertEqual(payment["tanggal_pembayaran"], "2024-07-04")
        self.assertEqual({r["pemeriksaan"] for r in review}, {
            "deposit_dipisahkan_berdasarkan_komentar_excel",
            "refund_dicatat_terpisah_berdasarkan_catatan_excel",
        })

        for unreviewed in (dict(row, row=33), dict(row, note=row["note"] + " dan air")):
            payments, review, _ = run_cleaning(unreviewed)
            self.assertEqual(payments, [])
            self.assertIn("cek_campuran_nonsewa_atau_modal", {r["pemeriksaan"] for r in review})

    def test_july_deposit_is_removed_and_repeated_refund_assumption_is_flagged(self):
        row = receipt(52, "05+16/07/2024", 1_500_000, sheet="SRC-001/32", period="2024-07")
        row.update(price=1_300_000, note="DP awal")
        payments, review, _ = run_cleaning(row)
        payment, = payments
        self.assertEqual(payment["nominal_alokasi_sewa"], 1_300_000)
        self.assertEqual(payment["status_pencocokan_excel"], "lunas")
        self.assertEqual(payment["tanggal_pembayaran_gabungan"], "2024-07-05|2024-07-16")
        self.assertEqual({r["pemeriksaan"] for r in review}, {
            "tanggal_gabungan_satu_debit", "deposit_dipisahkan_berdasarkan_komentar_excel",
            "kredit_diasumsikan_pengulangan_refund_juni",
        })

    def test_august_deposit_is_the_only_amount_removed_from_the_debit(self):
        row = receipt(57, "13+21/08/2024", 1_600_000, sheet="SRC-001/33", period="2024-08")
        row.update(price=1_400_000, note="New Aug")
        payments, review, _ = run_cleaning(row)
        payment, = payments
        self.assertEqual(payment["nominal_alokasi_sewa"], 1_400_000)
        self.assertEqual(payment["status_pencocokan_excel"], "lunas")
        self.assertEqual(payment["tanggal_pembayaran_gabungan"], "2024-08-13|2024-08-21")
        self.assertEqual({r["pemeriksaan"] for r in review}, {
            "tanggal_gabungan_satu_debit", "deposit_dipisahkan_berdasarkan_komentar_excel",
        })

    def test_september_deposit_is_removed_without_assigning_rent_to_one_day(self):
        row = receipt(63, "12 + 16/09/2024", 1_600_000, sheet="SRC-001/34", period="2024-09")
        row.update(price=1_400_000, dd=16, note="DP tgl 12")
        payments, review, _ = run_cleaning(row)
        payment, = payments
        self.assertEqual(payment["nominal_alokasi_sewa"], 1_400_000)
        self.assertEqual(payment["status_pencocokan_excel"], "lunas")
        self.assertEqual(payment["tanggal_pembayaran"], "")
        self.assertEqual(payment["tanggal_pembayaran_gabungan"], "2024-09-12|2024-09-16")
        self.assertEqual({r["pemeriksaan"] for r in review}, {
            "tanggal_gabungan_satu_debit", "deposit_dipisahkan_berdasarkan_komentar_excel",
        })

    def test_february_deposit_is_removed_with_refund_assumed_and_deduction_flagged(self):
        row = receipt(63, "22+25/02/2025", 1_800_000, sheet="SRC-001/39", period="2025-02")
        row.update(price=1_600_000, note="22 Feb Refund C12")
        payments, review, _ = run_cleaning(row)
        payment, = payments
        self.assertEqual(payment["nominal_alokasi_sewa"], 1_600_000)
        self.assertEqual(payment["status_pencocokan_excel"], "lunas")
        self.assertEqual(payment["tanggal_pembayaran_gabungan"], "2025-02-22|2025-02-25")
        self.assertEqual({r["pemeriksaan"] for r in review}, {
            "tanggal_gabungan_satu_debit", "deposit_dipisahkan_berdasarkan_tanggal_masuk",
            "refund_c12_diasumsikan_sesuai_arahan_bagus", "potongan_refund_dicatat_sesuai_asumsi_bagus",
        })

    def test_reviewed_deposits_and_advances_are_excluded_from_rent(self):
        cases = (
            ("SRC-001/27", 64, "2024-02", 1_500_000, 1_300_000),
            ("SRC-001/34", 57, "2024-09", 1_500_000, 1_400_000),
            ("SRC-001/37", 85, "2024-12", 1_600_000, 1_400_000),
            ("SRC-001/38", 41, "2025-01", 1_500_000, 1_300_000),
            ("SRC-001/39", 66, "2025-02", 1_700_000, 1_500_000),
            ("SRC-001/40", 24, "2025-03", 2_150_011, 1_300_000),
            ("SRC-001/41", 24, "2025-04", 1_500_000, 1_300_000),
            ("SRC-001/41", 56, "2025-04", 1_700_000, 1_500_000),
        )
        for sheet, number, period, debit, rent in cases:
            with self.subTest(sheet=sheet, row=number):
                paid_on = f"01+15/{period[5:]}/{period[:4]}"
                row = receipt(number, paid_on, debit, sheet=sheet, period=period)
                row["price"] = rent
                payments, review, _ = run_cleaning(row)
                payment, = payments
                self.assertEqual(payment["nominal_alokasi_sewa"], rent)
                self.assertEqual(payment["nominal_tagihan"], rent)
                self.assertEqual(payment["status_pencocokan_excel"], "lunas")
                self.assertEqual(payment["tanggal_pembayaran_gabungan"], f"{period}-01|{period}-15")
                self.assertTrue(any("sesuai_asumsi_bagus" in item["pemeriksaan"] for item in review))

    def test_disagreement_between_dd_and_note_holds_due_date(self):
        row = receipt(63, date(2025, 8, 5), 500)
        row["note"] = "Jatuh tempo tanggal 12"
        payments, review, _ = run_cleaning(row)
        self.assertEqual(payments[0]["tanggal_jatuh_tempo"], "")
        self.assertIn("dd_perlu_verifikasi", {entry["pemeriksaan"] for entry in review})

    def test_due_date_change_keeps_original_debit_and_uses_agreed_date(self):
        row = receipt(37, date(2023, 8, 1), 1_500_000, sheet="SRC-001/20", period="2023-07")
        row.update(price=1_200_000, dd=4, note="lebih 300rb, dimundurin jth tempo 7hr sblmnya tgl 28")
        payments, review, _ = run_cleaning(row)

        payment, = payments
        self.assertEqual(payment["nominal_debit_asli"], 1_500_000)
        self.assertEqual(payment["nominal_harga_asli"], 1_200_000)
        self.assertEqual(payment["dd_asli"], 4)
        self.assertEqual(payment["nominal_alokasi_sewa"], 1_200_000)
        self.assertEqual(payment["periode_tagihan"], "2023-07")
        self.assertEqual(payment["tanggal_jatuh_tempo"], "2023-08-04")
        self.assertEqual(payment["status_pencocokan_excel"], "lunas")
        self.assertIn("biaya_pindah_jatuh_tempo_dipisahkan", {item["pemeriksaan"] for item in review})
        with self.assertRaisesRegex(ValueError, "SRC-001/20 A37"):
            run_cleaning(dict(row, dd=5))

    def test_rent_for_one_and_a_half_months_is_kept_once_per_allocation(self):
        row = receipt(33, date(2023, 6, 12), 1_800_000, sheet="SRC-001/19", period="2023-06")
        row.update(price=1_200_000, dd=25, note="pengen jth tempo di tgl 25, jd bayar 1.5 bln")
        payments, _, _ = run_cleaning(row)

        self.assertEqual([p["nominal_debit_asli"] for p in payments], [1_800_000, ""])
        self.assertEqual([p["nominal_alokasi_sewa"] for p in payments], [1_200_000, 600_000])
        self.assertEqual([p["tanggal_jatuh_tempo"] for p in payments], ["2023-06-25", "2023-06-25"])
        self.assertEqual([p["status_jatuh_tempo"] for p in payments], ["excel", "asumsi"])
        self.assertEqual([p["status_pencocokan_excel"] for p in payments], ["lunas", "lunas"])

    def test_invalid_combination_is_not_partially_parsed(self):
        self.assertEqual(payment_dates("27+31/02/2025"), ())
        self.assertEqual(payment_dates("10 & 12 Agustus"), ())


if __name__ == "__main__":
    unittest.main()
