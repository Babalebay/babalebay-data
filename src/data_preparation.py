"""Baca dan bersihkan register penerimaan Kos Babalebay dari Excel privat."""

from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
from zipfile import is_zipfile

import msoffcrypto
from msoffcrypto.exceptions import InvalidKeyError
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter


REPO = Path(__file__).resolve().parents[1]
SOURCES = {"e440a4a6d30d": "SRC-001", "d685f96002b4": "SRC-002"}
# Konfirmasi WhatsApp pemilik pada 2 Desember 2026 untuk tagihan dalam kedua berkas.
OWNER_CONFIRMED_PAID_SOURCES = {"SRC-001", "SRC-002"}
ROOM_TABS = {"SRC-001": (51, 52), "SRC-002": (22, 23)}
JULY_TAB = "SRC-001/45"
CONFIRMED_DEPOSIT_ROW = ("SRC-001/37", "A", 64)
REVIEWED_LATE_FEE_ROW = ("SRC-002/3", "A", 95)
REVIEWED_C11_DEPOSIT_ROW = ("SRC-002/4", "A", 101)
D2_OCTOBER_2024_ROW = ("SRC-001/35", "A", 52)
JULY_2024_A9 = ("SRC-001/32", "A", 32)
D5_NOVEMBER_DP = ("SRC-001/36", "A", 85)
D5_DECEMBER_PAYMENT = ("SRC-001/37", "A", 82)
D3_MAY_DP = ("SRC-001/42", "A", 113)
D3_JUNE_PAYMENT = ("SRC-001/43", "A", 113)
EXCEL_DEPOSIT_ROWS = {("SRC-001/37", "A", 59), ("SRC-001/37", "A", 60)}
OCCUPANT_CHANGES = {
    # April E55 gives both due days, and R55–S55 record the new deposit.
    ("SRC-001/29", "A", 55): {
        "dates": (date(2024, 4, 1), date(2024, 4, 29)),
        "previous_rent": 1_300_000, "current_rent": 1_300_000, "deposit": 200_000,
        "source_dd": "1+29", "previous_dd": 1, "current_dd": 29,
    },
    # September J53 and W53 identify the change and deposit. Bagus supplied the bill assumption.
    ("SRC-001/34", "A", 53): {
        "dates": (date(2024, 9, 2), date(2024, 9, 29)),
        "previous_rent": 1_300_000, "current_rent": 1_400_000, "deposit": 200_000,
        "source_dd": "29", "previous_dd": None, "current_dd": 29,
        "review_reasons": (
            "tagihan_penghuni_lama_diasumsikan_sesuai_arahan_bagus",
            "refund_penghuni_lama_diasumsikan_sesuai_arahan_bagus",
            "potongan_refund_dicatat_sesuai_asumsi_bagus",
        ),
    },
}
# Baris dengan alokasi yang didukung bukti Excel di daftar cek 315 penerimaan.
REVIEWED_QRIS_AMOUNTS = {
    # Metode sewa dicek per penghuni. Baris 45 mengikuti perubahan kode dari A22 ke A10.
    "SRC-001/40": (
        (30, 71), (35, 121), (44, 211), (45, 221), (57, 73), (59, 103),
        (67, 183), (79, 24), (83, 64),
    ),
    "SRC-001/41": (
        (27, 41), (30, 71), (32, 91), (33, 101), (35, 121), (37, 141),
        (40, 171), (41, 181), (57, 73), (59, 103), (60, 113), (61, 123),
        (65, 163), (66, 173), (67, 183), (79, 24), (84, 74), (87, 104), (91, 144),
    ),
    "SRC-001/42": (
        (57, 11), (59, 31), (60, 41), (63, 71), (66, 101), (68, 121),
        (70, 141), (73, 171), (74, 181), (85, 23), (87, 86), (90, 73),
        (92, 103), (93, 113), (94, 123), (96, 143), (98, 163), (99, 173),
        (112, 24), (116, 64), (117, 74), (119, 94), (122, 124), (126, 164),
    ),
    "SRC-001/43": (
        (57, 11), (60, 41), (63, 71), (66, 101), (68, 121), (70, 141),
        (73, 171), (76, 153), (77, 211), (87, 86), (89, 63), (90, 73), (92, 103),
        (116, 64), (126, 164),
    ),
    "SRC-001/45": (
        (65, 11), (71, 71), (76, 121), (78, 141), (81, 171), (85, 211),
        (95, 86), (97, 63), (104, 314), (123, 54), (127, 94), (134, 164),
    ),
    "SRC-002/2": (
        (65, 11), (68, 41), (71, 71), (74, 101), (76, 121), (81, 171),
        (95, 43), (97, 63),
    ),
    "SRC-002/3": (
        (65, 11), (68, 41), (71, 71), (74, 101), (76, 121), (81, 71),
    ),
    "SRC-002/4": (
        (65, 11), (66, 21), (67, 31), (68, 41), (71, 71), (76, 121),
        (81, 171), (95, 86),
    ),
    "SRC-002/5": (
        (67, 31), (71, 71), (76, 121), (81, 171), (95, 43),
    ),
    "SRC-002/6": (
        (65, 11), (67, 31), (68, 41), (71, 71), (81, 71), (95, 43),
    ),
}
REVIEWED_DEPOSIT_ROWS = {
    "SRC-001/21": (65,),
    "SRC-001/22": (34, 37, 52, 57),
    "SRC-001/23": (27, 34, 52),
    "SRC-001/24": (35,),
    "SRC-001/25": (35,),
    "SRC-001/27": (39,),
    "SRC-001/29": (41,),
    "SRC-001/32": (27,),
    "SRC-001/34": (34, 51, 61),
    "SRC-001/35": (65,),
    "SRC-001/36": (27, 31),
    "SRC-001/37": (37, 65, 84, 91),
    "SRC-001/38": (37, 38, 63),
    "SRC-001/39": (52, 53, 54, 56, 57, 61, 81),
    "SRC-001/42": (118,),
    "SRC-001/43": (62, 114, 118),
    "SRC-001/45": (72, 128),
    "SRC-002/2": (79, 84, 94, 105, 127, 129),
    "SRC-002/3": (72, 92, 100, 124),
    "SRC-002/4": (84, 104, 121, 134),
    "SRC-002/6": (101, 121, 129),
}
RENT_DEBIT_ADJUSTMENTS = {
    ("SRC-001/8", "A", 26): (295_000, "biaya_pindah_jatuh_tempo_dipisahkan"),
    ("SRC-001/11", "A", 38): (100_000, "sewa_kasur_dipisahkan_berdasarkan_keterangan"),
    ("SRC-001/15", "A", 29): (200_000, "dp_batal_dipisahkan_berdasarkan_keterangan"),
    ("SRC-001/19", "A", 37): (300_000, "biaya_pindah_jatuh_tempo_dipisahkan"),
    ("SRC-001/20", "A", 37): (300_000, "biaya_pindah_jatuh_tempo_dipisahkan"),
    ("SRC-001/27", "A", 64): (200_000, "deposit_dipisahkan_sesuai_asumsi_bagus"),
    ("SRC-001/28", "A", 26): (100_000, "cicilan_deposit_dipisahkan_berdasarkan_riwayat"),
    ("SRC-001/28", "A", 59): (100_000, "cicilan_deposit_dipisahkan_berdasarkan_riwayat"),
    ("SRC-001/30", "A", 32): (
        200_000,
        "deposit_dipisahkan_berdasarkan_tanggal_masuk",
        "refund_dicatat_terpisah_berdasarkan_catatan_excel",
    ),
    JULY_2024_A9: (
        200_000,
        "deposit_dipisahkan_berdasarkan_komentar_excel",
        "refund_dicatat_terpisah_berdasarkan_catatan_excel",
    ),
    ("SRC-001/32", "A", 34): (200_000, "deposit_dipisahkan_berdasarkan_komentar_excel"),
    ("SRC-001/32", "A", 52): (
        200_000,
        "deposit_dipisahkan_berdasarkan_komentar_excel",
        "kredit_diasumsikan_pengulangan_refund_juni",
    ),
    ("SRC-001/33", "A", 57): (200_000, "deposit_dipisahkan_berdasarkan_komentar_excel"),
    ("SRC-001/33", "A", 65): (260_000, "biaya_pindah_jatuh_tempo_dipisahkan"),
    ("SRC-001/34", "A", 57): (100_000, "deposit_dipisahkan_sesuai_asumsi_bagus"),
    ("SRC-001/34", "A", 63): (200_000, "deposit_dipisahkan_berdasarkan_komentar_excel"),
    D2_OCTOBER_2024_ROW: (200_000, "deposit_dipisahkan_berdasarkan_komentar_excel"),
    ("SRC-001/35", "A", 61): (
        200_000,
        "deposit_dipisahkan_berdasarkan_bukti_excel",
        "refund_dicatat_terpisah_berdasarkan_catatan_excel",
    ),
    ("SRC-001/36", "A", 67): (100_000, "air_dipisahkan_sesuai_asumsi_bagus"),
    ("SRC-001/37", "A", 79): (
        200_000,
        "deposit_dipisahkan_berdasarkan_komentar_excel",
        "catatan_k79_dicatat_di_luar_sewa_sesuai_asumsi_bagus",
    ),
    ("SRC-001/37", "A", 85): (
        200_000,
        "deposit_dipisahkan_sesuai_asumsi_bagus",
        "refund_dan_potongan_diasumsikan_sesuai_arahan_bagus",
    ),
    ("SRC-001/38", "A", 31): (200_000, "deposit_dipisahkan_berdasarkan_catatan_kas"),
    ("SRC-001/38", "A", 33): (
        200_000,
        "deposit_dipisahkan_berdasarkan_bukti_excel",
        "refund_dicatat_terpisah_berdasarkan_catatan_excel",
    ),
    ("SRC-001/38", "A", 41): (
        200_000,
        "deposit_dipisahkan_sesuai_asumsi_bagus",
        "potongan_air_diperkirakan_dari_plan",
    ),
    ("SRC-001/39", "A", 63): (
        200_000,
        "deposit_dipisahkan_berdasarkan_tanggal_masuk",
        "refund_c12_diasumsikan_sesuai_arahan_bagus",
        "potongan_refund_dicatat_sesuai_asumsi_bagus",
    ),
    ("SRC-001/39", "A", 66): (
        200_000,
        "deposit_dipisahkan_sesuai_asumsi_bagus",
        "potongan_air_aktual_tidak_tercatat",
    ),
    ("SRC-001/40", "A", 24): (
        850_011,
        "dp_dan_sisa_debit_dipisahkan_sesuai_asumsi_bagus",
        "refund_dicatat_terpisah_berdasarkan_catatan_excel",
    ),
    ("SRC-001/40", "A", 26): (31, "kode_unik_qris_dipisahkan"),
    ("SRC-001/40", "A", 60): (
        200_000,
        "deposit_dipisahkan_berdasarkan_bukti_excel",
        "refund_dicatat_terpisah_berdasarkan_catatan_excel",
    ),
    ("SRC-001/41", "A", 24): (200_000, "deposit_dipisahkan_sesuai_asumsi_bagus"),
    ("SRC-001/41", "A", 26): (31, "kode_unik_qris_dipisahkan"),
    ("SRC-001/41", "A", 56): (200_000, "deposit_dipisahkan_sesuai_asumsi_bagus"),
    ("SRC-001/41", "A", 86): (2 * 94, "kode_unik_qris_dipisahkan"),
    ("SRC-001/45", "A", 130): (100_000, "setoran_deposit_dipisahkan_berdasarkan_keterangan"),
    REVIEWED_LATE_FEE_ROW: (300_000, "denda_dipisahkan_berdasarkan_keterangan"),
    REVIEWED_C11_DEPOSIT_ROW: (200_000, "deposit_dipisahkan_berdasarkan_bukti_excel"),
    ("SRC-002/5", "A", 84): (200_000, "deposit_dipisahkan_berdasarkan_pergantian_penghuni"),
    **{
        (sheet, "A", row): (code_amount, "kode_unik_qris_dipisahkan")
        for sheet, entries in REVIEWED_QRIS_AMOUNTS.items()
        for row, code_amount in entries
    },
    **{
        (sheet, "A", row): (200_000, "deposit_dipisahkan_berdasarkan_bukti_excel")
        for sheet, rows in REVIEWED_DEPOSIT_ROWS.items()
        for row in rows
    },
}
CROSS_MONTH_RENT_ALLOCATIONS = {
    # J27 mencatat sewa sampai tanggal 27 dan DP untuk September. H27 mencatat deposit.
    ("SRC-001/21", "A", 27): {
        "room": "A4", "date": date(2023, 8, 29), "price": 800_000,
        "deposit": 200_000, "bill_prices": {"2023-08": 400_000},
        "parts": (("2023-09", 300_000, 3), ("2023-08", 400_000, None)),
    },
    ("SRC-001/22", "A", 27): {
        "room": "A4", "date": date(2023, 9, 2), "price": 800_000,
        "parts": (("2023-09", 500_000, 3),),
    },
    # C13. J62 Desember merujuk DP November. R62–S62 mencatat deposit.
    ("SRC-001/36", "A", 62): {
        "room": "C13", "date": date(2024, 11, 26), "price": 1_500_000,
        "parts": (("2024-12", 700_000, 7),),
    },
    ("SRC-001/37", "A", 62): {
        "room": "C13", "date": date(2024, 12, 7), "price": 1_500_000, "deposit": 200_000,
        "parts": (("2024-12", 800_000, 7),),
    },
    # C17. Kekurangan Desember di J66 dilunasi pada 2 Januari.
    ("SRC-001/37", "A", 66): {
        "room": "C17", "date": date(2024, 12, 29), "price": 1_500_000,
        "parts": (("2024-12", 1_300_000, 29),),
    },
    ("SRC-001/38", "A", 66): {
        "room": "C17", "date": date(2025, 1, 2), "price": 1_500_000,
        "parts": (("2024-12", 200_000, 29),),
    },
    # D6. J83 membawa saldo lebih Rp50.000 dari penerimaan Desember ke tagihan Januari.
    ("SRC-001/37", "A", 83): {
        "room": "D6", "date": date(2024, 12, 22), "price": 1_300_000,
        "parts": (("2024-12", 1_300_000, 19), ("2025-01", 50_000, 19)),
    },
    ("SRC-001/38", "A", 83): {
        "room": "D6", "date": date(2025, 1, 22), "price": 1_300_000,
        "parts": (("2025-01", 1_250_000, 19),),
    },
    # Kedua J60 merujuk DP Februari. H60 Januari memuat refund penghuni sebelumnya.
    ("SRC-001/38", "A", 60): {
        "room": "C11", "date": date(2025, 1, 30), "price": 1_500_000,
        "separate_note_fragment": "refund deposit ",
        "parts": (("2025-02", 500_000, 2),),
    },
    ("SRC-001/39", "A", 60): {
        "room": "C11", "date": date(2025, 2, 2), "price": 1_500_000, "deposit": 200_000,
        "parts": (("2025-02", 1_000_000, 2),),
    },
    # K90 mencatat sisa Rp200.000 tanggal 4. K123 Mei merujuk sisa kamar dan air.
    ("SRC-001/41", "A", 90): {
        "room": "D13", "date": date(2025, 4, 30), "price": 1_400_000, "qris": 134,
        "parts": (("2025-04", 1_200_000, 30),),
    },
    ("SRC-001/42", "A", 123): {
        "room": "D13", "date_text": "4 may + 30 may", "price": 1_400_000,
        "dates": (date(2025, 5, 4), date(2025, 5, 30)),
        "unallocated": 5_534, "separate_note_fragment": " + air",
        "parts": (("2025-04", 200_000, 30), ("2025-05", 1_400_000, 30)),
    },
    # J93 November merujuk DP Oktober. Selisih Rp200.000 diasumsikan deposit awal.
    ("SRC-002/4", "A", 93): {
        "room": "C2", "date": date(2025, 10, 18), "price": 1_500_000,
        "parts": (("2025-11", 300_000, 5),),
    },
    ("SRC-002/5", "A", 93): {
        "room": "C2", "date": date(2025, 11, 5), "price": 1_500_000, "unallocated": 200_000,
        "parts": (("2025-11", 1_200_000, 5),),
    },
    # D14. G132 Oktober memisahkan deposit dan DP. J132 November mencatat sisanya.
    ("SRC-002/4", "A", 132): {
        "room": "D14", "date": date(2025, 10, 17), "price": 1_400_000, "deposit": 200_000,
        "parts": (("2025-11", 500_000, 3),),
    },
    ("SRC-002/5", "A", 132): {
        "room": "D14", "date": date(2025, 11, 5), "price": 1_400_000,
        "parts": (("2025-11", 900_000, 3),),
    },
}
# Harga di Excel masih memakai tarif AC atau tarif sebulan penuh pada baris ini.
REVIEWED_RENT_PRICES = {
    ("SRC-001/1", "A", 34): (1_200_000, 800_000, "tarif_non_ac_berdasarkan_keterangan"),
    ("SRC-001/1", "A", 38): (1_200_000, 800_000, "tarif_non_ac_berdasarkan_keterangan"),
    ("SRC-001/2", "A", 35): (1_200_000, 800_000, "tarif_non_ac_berdasarkan_keterangan"),
    ("SRC-001/7", "A", 35): (1_200_000, 800_000, "tarif_sebelum_pindah_berdasarkan_tab_pembanding"),
    ("SRC-001/8", "A", 37): (1_200_000, 800_000, "tarif_non_ac_berdasarkan_keterangan"),
    ("SRC-001/9", "A", 37): (1_200_000, 800_000, "tarif_non_ac_berdasarkan_keterangan"),
    ("SRC-001/17", "A", 35): (1_200_000, 800_000, "tarif_non_ac_berdasarkan_keterangan"),
    ("SRC-001/27", "A", 27): (1_200_000, 1_000_000, "kompensasi_ac_dikonfirmasi_pemilik"),
    ("SRC-001/30", "A", 63): (1_300_000, 500_000, "tarif_perpanjangan_berdasarkan_keterangan"),
    ("SRC-001/36", "A", 84): (1_400_000, 400_000, "tarif_perpanjangan_berdasarkan_keterangan"),
    ("SRC-001/37", "A", 84): (1_400_000, 700_000, "tarif_setengah_bulan_berdasarkan_keterangan"),
    ("SRC-001/41", "A", 58): (1_500_000, 800_000, "tarif_perpanjangan_berdasarkan_keterangan"),
    ("SRC-001/45", "A", 68): (1_300_000, 150_000, "tarif_perpanjangan_berdasarkan_keterangan"),
    ("SRC-001/45", "A", 100): (1_500_000, 200_000, "tarif_perpanjangan_berdasarkan_keterangan"),
    ("SRC-002/3", "A", 128): (1_400_000, 350_000, "tarif_perpanjangan_berdasarkan_keterangan"),
    ("SRC-002/3", "A", 132): (1_400_000, 700_000, "tarif_perpanjangan_berdasarkan_keterangan"),
}
REVIEWED_RENT_SPLITS = {
    # J24 Oktober mencatat perpanjangan 25–30. J24 November mencatat pembayaran di muka.
    ("SRC-001/11", "A", 24): {
        "price": 800_000,
        "parts": (
            (date(2022, 10, 30), "2022-11", 800_000, 5),
            (date(2022, 10, 30), "2022-10", 200_000, 30),
        ),
    },
    # J32 mencatat tambahan satu minggu. DATE hanya memuat satu tanggal.
    ("SRC-001/15", "A", 32): {
        "price": 800_000,
        "parts": (
            (date(2023, 2, 21), "2023-02", 800_000, 21),
            (date(2023, 2, 21), "2023-02", 200_000, None),
        ),
    },
    # J33 mencatat pembayaran 1,5 bulan saat pindah jatuh tempo. Porsi setengah bulan adalah sewa.
    ("SRC-001/19", "A", 33): {
        "price": 1_200_000,
        "parts": (
            (date(2023, 6, 12), "2023-06", 1_200_000, 25),
            (date(2023, 6, 12), "2023-06", 600_000, None),
        ),
    },
    # J52 mencatat dua perpanjangan, masing-masing sampai 31 Mei dan 10 Juni.
    ("SRC-001/30", "A", 52): {
        "price": 1_300_000,
        "parts": (
            (date(2024, 5, 21), "2024-05", 500_000, 21),
            (date(2024, 5, 30), "2024-06", 500_000, None),
        ),
    },
    ("SRC-001/36", "A", 38): {
        "price": 1_200_000,
        "parts": (
            (date(2024, 11, 14), "2024-11", 1_200_000, 14),
            (date(2024, 11, 29), "2024-12", 650_000, 31),
        ),
    },
    ("SRC-002/3", "A", 131): {
        "price": 1_400_000, "unallocated": 200_000,
        "review_reason": "sewa_dibagi_berdasarkan_pergantian_penghuni",
        "parts": (
            (date(2025, 9, 14), "2025-09", 700_000, 11),
            (date(2025, 9, 14), "2025-09", 1_400_000, 24),
        ),
    },
    ("SRC-002/5", "A", 130): {
        "price": 1_400_000, "unallocated": 200_000,
        "review_reason": "sewa_dibagi_berdasarkan_pergantian_penghuni",
        "parts": (
            (date(2025, 11, 3), "2025-11", 700_000, 3),
            (date(2025, 11, 3), "2025-11", 1_400_000, 16),
        ),
    },
}
# Dasar per baris ada di cleaning log bagian kelengkapan alokasi sewa dan jatuh tempo.
ASSUMED_RENT_ROWS = {
    ("SRC-001/1", "A"): (25,), ("SRC-001/12", "A"): (29,),
    ("SRC-001/14", "N"): (26, 33), ("SRC-001/14", "A"): (38,),
    ("SRC-001/17", "A"): (34,), ("SRC-001/19", "A"): (42,), ("SRC-001/22", "A"): (61,),
    ("SRC-001/24", "A"): (55,), ("SRC-001/25", "A"): (34, 54),
    ("SRC-001/26", "A"): (30,), ("SRC-001/31", "A"): (55,),
    ("SRC-001/33", "A"): (26,), ("SRC-001/34", "A"): (26,), ("SRC-001/37", "A"): (82,),
    ("SRC-001/40", "A"): (25, 33, 36, 78, 85, 89), ("SRC-001/41", "A"): (82, 89),
    ("SRC-001/42", "A"): (58, 64, 69, 113, 115), ("SRC-001/43", "A"): (58, 100),
    ("SRC-001/45", "A"): (66,), ("SRC-002/2", "A"): (66, 123, 134),
    ("SRC-002/3", "A"): (123,), ("SRC-002/4", "A"): (128,), ("SRC-002/5", "A"): (66,),
    ("SRC-002/6", "A"): (66,),
}
ASSUMED_RENT_PERIODS = {
    ("SRC-001/24", "A", 55): "2023-12",
    ("SRC-001/42", "A", 113): "2025-06",
}
# Penyesuaian tagihan bersih. Alokasi kas tetap asumsi sampai riwayatnya jelas.
RECONCILED_NET_BILLS = {
    ("SRC-001/14", "A", 38): (1_200_000, 300_000, "tagihan_bersih_setelah_refund_berhenti"),
    ("SRC-001/34", "A", 26): (1_200_000, 200_000, "tagihan_bersih_setelah_saldo_lebih"),
}
# Tanggal di sel Excel dan koreksi tahun yang didukung tab pembanding.
PAYMENT_DATE_CORRECTIONS = {
    ("SRC-001/14", "N", 26): (date(2023, 12, 31), date(2022, 12, 31)),
    ("SRC-001/14", "N", 33): (date(2023, 12, 31), date(2022, 12, 31)),
    ("SRC-001/25", "A", 34): (date(2024, 12, 31), date(2023, 12, 31)),
    ("SRC-001/25", "A", 54): (date(2024, 12, 29), date(2023, 12, 29)),
}
ASSUMED_SPLIT_RENT_ROWS = {
    ("SRC-001/36", "A", 38), ("SRC-002/3", "A", 131), ("SRC-002/4", "A", 93),
    ("SRC-002/5", "A", 93), ("SRC-002/5", "A", 130),
}
EXCLUDED_RENT_ROWS = {
    ("SRC-001/18", "A", 59), ("SRC-001/25", "A", 55), ("SRC-001/31", "A", 44),
    ("SRC-001/33", "A", 55), ("SRC-001/36", "A", 85), ("SRC-001/39", "A", 91),
}
ASSUMED_DUE_DATES = {
    "SRC-001/15:A32-perpanjangan": "2023-02-21",
    "SRC-001/15:A52": "2023-02-28", "SRC-001/15:A59": "2023-02-28",
    "SRC-001/17:A38": "2023-04-30",
    "SRC-001/19:A33-perpanjangan": "2023-06-25", "SRC-001/19:A38": "2023-06-30",
    "SRC-001/21:A27-2023-08": "2023-08-27", "SRC-001/22:A38": "2023-09-30",
    "SRC-001/24:A56": "2023-11-30",
    "SRC-001/27:A29": "2024-02-29", "SRC-001/27:A54": "2024-02-29", "SRC-001/27:A61": "2024-02-29",
    "SRC-001/29:A29": "2024-04-30", "SRC-001/30:A52-perpanjangan": "2024-06-10",
    "SRC-001/31:A29": "2024-06-30", "SRC-001/34:A29": "2024-09-30", "SRC-001/34:A53-lama": "2024-09-01",
    "SRC-001/36:A29": "2024-11-30",
    "SRC-001/39:A26": "2025-02-28", "SRC-001/39:A27": "2025-02-28", "SRC-001/39:A30": "2025-02-28",
    "SRC-001/39:A31": "2025-02-28", "SRC-001/39:A37": "2025-02-28", "SRC-001/39:A79": "2025-02-28",
    "SRC-001/39:A80": "2025-02-28", "SRC-001/39:A90": "2025-02-28",
    "SRC-001/41:A37": "2025-04-01", "SRC-001/42:A113": "2025-06-05", "SRC-001/45:A68": "2025-07-31",
    "SRC-002/3:A95": "2025-09-06", "SRC-002/4:A101": "2025-10-13", "SRC-002/6:A129": "2025-12-16",
}
# Periode lembar didukung catatan meski tanggal, DD, atau nominalnya butuh penyesuaian.
REVIEWED_BILL_PERIOD_ROWS = {
    ("SRC-001/18", "A", 60), ("SRC-001/22", "A", 38), ("SRC-001/23", "A", 27),
    ("SRC-001/20", "A", 37),
    ("SRC-001/34", "A", 34), ("SRC-001/38", "A", 37), ("SRC-001/39", "A", 61),
    ("SRC-001/41", "A", 87), D2_OCTOBER_2024_ROW,
}
# J mencatat perubahan DD. Untuk Juli 2023, DD baru jatuh di bulan berikutnya.
REVIEWED_DUE_DATES = {
    ("SRC-001/8", "A", 26): (25, "ganti jatuh tempo tgl 15→25", date(2022, 7, 25)),
    ("SRC-001/20", "A", 37): (4, "lebih 300rb, dimundurin jth tempo 7hr sblmnya tgl 28", date(2023, 8, 4)),
    ("SRC-001/33", "A", 65): (22, "move to 22 to 28", date(2024, 8, 28)),
}
# Bukti dari DD, riwayat kamar, dan dua tab sekitar dicatat di daftar cek privat.
REVIEWED_SHEET_BILL_ROWS = {
    ("SRC-001/2", "A"): (39,),
    ("SRC-001/3", "A"): (25, 26),
    ("SRC-001/5", "A"): (25,),
    ("SRC-001/6", "A"): (25,),
    ("SRC-001/7", "A"): (25,),
    ("SRC-001/9", "A"): (25,),
    ("SRC-001/10", "A"): (25,),
    ("SRC-001/11", "A"): (25,),
    ("SRC-001/12", "A"): (25,),
    ("SRC-001/13", "A"): (25,),
    ("SRC-001/14", "N"): (28, 29),
    ("SRC-001/15", "A"): (53, 55, 60),
    ("SRC-001/17", "A"): (59,),
    ("SRC-001/19", "A"): (60,),
    ("SRC-001/20", "A"): (56, 60),
    ("SRC-001/21", "A"): (55, 56),
    ("SRC-001/24", "A"): (27, 34, 58),
    ("SRC-001/26", "A"): (34,),
    ("SRC-001/27", "A"): (60,),
    ("SRC-001/28", "A"): (60,),
    ("SRC-001/29", "A"): (60,),
    ("SRC-001/30", "A"): (60,),
    ("SRC-001/31", "A"): (60,),
    ("SRC-001/32", "A"): (24, 53, 60),
    ("SRC-001/33", "A"): (53, 60),
    ("SRC-001/34", "A"): (24,),
    ("SRC-001/35", "A"): (60,),
    ("SRC-001/36", "A"): (24, 34, 87),
    ("SRC-001/37", "A"): (24, 87),
    ("SRC-001/38", "A"): (24, 62, 87),
    ("SRC-001/40", "A"): (32,),
    ("SRC-002/2", "A"): (121,),
}
CORE_FIELDS = ("no", "date", "detail", "price", "debit")
CODE = re.compile(r"[a-z]+[0-9]+")
LEGACY_ROOM = re.compile(r"^kamar kos\s*#\s*([a-z]?)([0-9]+)(?=-ac\b|[\s(]|$)")
NON_RENT = re.compile(r"\b(?:modal|capital|investasi|depo(?:sit)?|jaminan|listrik|air|denda|maintenance)\b")
STATUS_MARKERS = {
    "lunas": re.compile(r"\b(?:sudah|sdh|udah)\s+(?:lunas|bayar|dibayar)\b|\blunas\b"),
    "belum_bayar": re.compile(r"\b(?:belum|blm)\s+(?:bayar|dibayar|lunas)\b"),
    "parsial": re.compile(r"\b(?:parsial|cicil\w*|sebagian|kurang bayar|sisa tagihan)\b"),
    "persetujuan": re.compile(r"\b(?:disetujui|ditolak|terverifikasi|belum diverifikasi)\b"),
}
MONTHS = {
    name: f"{number:02d}"
    for number, names in enumerate((
        "jan januari january", "feb februari february", "mar maret march",
        "apr april", "mei may", "jun juni june", "jul juli july",
        "agu agustus aug august", "sep sept september", "okt oktober oct october",
        "nov november", "des desember dec december",
    ), 1)
    for name in names.split()
}
MONTH_PATTERN = "|".join(MONTHS)
PERIOD_PATTERN = re.compile(rf"\b({MONTH_PATTERN})[\s,./'-]+(20\d{{2}})\b")
SPLIT_DATES = r"\s*[+&,]\s*"
COMBINED_DATES = re.compile(
    rf"(?P<days>\d{{1,2}}(?:{SPLIT_DATES}\d{{1,2}})+)"
    rf"(?:/(?P<month>\d{{1,2}})/|\s+(?P<name>{MONTH_PATTERN})\s+)(?P<year>20\d{{2}})"
)


@dataclass
class Ledger:
    records: list
    uncoded: list
    skipped: dict
    coverage: Counter
    july_ids: list
    room_codes: set
    period_corrections: list = field(default_factory=list)


def read_book(path, raw):
    if is_zipfile(path):
        return load_workbook(path, read_only=True, data_only=True, keep_links=False)
    for note in sorted(raw.rglob("*.txt")):
        for line in note.read_text(encoding="utf-8-sig").splitlines():
            candidates = [line, *[line.partition(sep)[2] for sep in (":", "=") if sep in line]]
            for password in dict.fromkeys(item.strip().strip("'\x60\"") for item in candidates):
                if not password:
                    continue
                with path.open("rb") as source_file:
                    book = msoffcrypto.OfficeFile(source_file)
                    try:
                        book.load_key(password=password, verify_password=True)
                    except InvalidKeyError:
                        continue
                    decrypted = BytesIO()
                    book.decrypt(decrypted, verify_integrity=True)
                decrypted.seek(0)
                return load_workbook(decrypted, read_only=True, data_only=True, keep_links=False)
    raise ValueError("Berkas Excel tidak bisa dibuka dengan catatan kata sandi yang tersedia.")


def norm(value):
    return " ".join(value.casefold().split()) if isinstance(value, str) else value


def blank(value):
    return norm(value) in (None, "")


def excel_date(value):
    if isinstance(value, datetime):
        return value.date()
    return value if isinstance(value, date) else None


def amount(value):
    return Decimal(str(value)) if type(value) in (int, float) else None


def identifier(value):
    return (type(value) is int and value > 0
            or isinstance(value, str) and bool(re.fullmatch(r"[a-z]+[0-9]+|[0-9]+", norm(value))))


def calendar_months(first_year, first_month, count):
    start = first_year * 12 + first_month - 1
    return [f"{n // 12:04d}-{n % 12 + 1:02d}" for n in range(start, start + count)]


PERIODS = {
    "SRC-001": calendar_months(2021, 12, 44) + ["2025-07"],
    "SRC-002": calendar_months(2025, 7, 6),
}


def is_header(row, anchor):
    return (norm(row[anchor - 2]) == "no" and norm(row[anchor - 1]) == "date"
            and norm(row[anchor]) == "perincian" and norm(row[anchor + 3]) == "harga"
            and norm(row[anchor + 4]) in {"debet", "debit", "debet kamar"})


def stated_periods(text):
    return {f"{year}-{MONTHS[month]}" for month, year in PERIOD_PATTERN.findall(str(norm(text)))}


def verify_period(heading, summaries, period, location, ledger):
    if stated_periods(heading) == {period}:
        return
    if (location["sheet"] == "SRC-001/24" and stated_periods(heading) == {"2023-10"}
            and all(stated_periods(summaries.get(key)) == {period}
                    for key in ("pendapatan", "pengeluaran"))):
        ledger.period_corrections.append(location)
        return
    raise ValueError(f"Cek judul pembukuan di {location['sheet']} blok {location['block']}.")


def read_month(sheet, source, sheet_no, period, ledger):
    sheet_id = f"{source}/{sheet_no}"
    if period == "2025-07":
        ledger.july_ids.append(sheet_id)
    anchors = (2, 15) if source == "SRC-001" and sheet_no in (13, 14) else (2,)
    ledger.coverage[source, "lembar"] += 1
    note_columns = {}
    room_blocks = {}
    headings = {}
    summaries = defaultdict(dict)
    started = Counter()
    for row_no, row in enumerate(sheet.iter_rows(max_col=24, values_only=True), 1):
        for anchor in anchors:
            if started[anchor] >= 2:
                continue
            if is_header(row, anchor):
                started[anchor] += 1
                if started[anchor] == 1:
                    block = get_column_letter(anchor - 1)
                    if norm(row[anchor + 2]) != "dd":
                        raise ValueError(f"Cek header DD di {sheet_id} blok {block}.")
                    heading_row, heading = headings.get(anchor, (row_no, None))
                    verify_period(heading, summaries[anchor], period,
                                  {"sheet": sheet_id, "block": block, "row": heading_row}, ledger)
                    note_columns[anchor] = next(
                        (i for i in range(anchor + 5, anchor + 9)
                         if norm(row[i]) == "keterangan"), None)
                    ledger.coverage[source, "blok"] += 1
                continue
            if started[anchor] != 1:
                title = norm(row[anchor - 1])
                if isinstance(title, str) and title.startswith("pembukuan"):
                    headings[anchor] = (row_no, title)
                summary = str(norm(row[anchor + 3]))
                for label in ("pendapatan", "pengeluaran"):
                    if summary.startswith(label):
                        summaries[anchor][label] = summary
                continue

            no, tx_date, detail = row[anchor - 2:anchor + 1]
            price, debit = row[anchor + 3:anchor + 5]
            note_idx = note_columns[anchor]
            note = row[note_idx] if note_idx is not None else None
            block_header = re.fullmatch(r"blok ([a-z])", str(norm(detail)))
            if block_header:
                room_blocks[anchor] = block_header[1]
            has_core = any(not blank(x) for x in (tx_date, detail, price, debit))
            location = {
                "sheet": sheet_id, "block": get_column_letter(anchor - 1), "row": row_no,
            }
            if not identifier(no):
                ledger.skipped[source]["tanpa nomor/kode, ada isi utama"] += int(has_core)
                if amount(debit):
                    ledger.uncoded.append({**location, "date_missing": blank(tx_date)})
                    ledger.skipped[source]["debit bukan nol, tanpa nomor/kode"] += 1
                continue
            if not has_core and blank(note):
                ledger.skipped[source]["slot hanya bernomor"] += 1
                continue
            record = {
                **location, "source": source, "period": period, "no": no, "date": tx_date,
                "detail": detail, "price": price, "debit": debit, "note": note,
                "room_block": room_blocks.get(anchor, ""), "dd": row[anchor + 2],
            }
            if (sheet_id, location["block"], row_no) in EXCEL_DEPOSIT_ROWS:
                # Dec '24: AIR Plan/Act di M:N, tanggal masuk dan nominal deposit di R:S.
                record.update(air_amounts=row[12:14], deposit_date=row[17], deposit_amount=row[18])
            if (sheet_id, location["block"], row_no) == D3_JUNE_PAYMENT:
                record["deposit_refund"] = row[8]
            ledger.records.append(record)
        if all(started[anchor] == 2 for anchor in anchors):
            break
    if any(started[anchor] != 2 for anchor in anchors):
        raise ValueError(f"Blok penerimaan perlu ditinjau di {sheet_id}.")


def load_ledger(raw):
    files = {}
    for path in raw.rglob("*.xlsx"):
        source = SOURCES.get(sha256(path.read_bytes()).hexdigest()[:12])
        if source:
            files[source] = path
    if set(files) != set(SOURCES.values()):
        raise FileNotFoundError("Cocokkan kembali dua berkas Excel dengan inventaris sumber.")
    ledger = Ledger([], [], defaultdict(Counter), Counter(), [], set())
    for source, path in sorted(files.items()):
        workbook = read_book(path, raw)
        try:
            for sheet_no, period in enumerate(PERIODS[source], 1):
                read_month(workbook.worksheets[sheet_no - 1], source, sheet_no, period, ledger)
            for sheet_no in ROOM_TABS[source]:
                sheet = workbook.worksheets[sheet_no - 1]
                ledger.room_codes.update(norm(value) for (value,) in sheet.iter_rows(
                    min_row=4, max_col=1, values_only=True
                ) if isinstance(value, str) and CODE.fullmatch(norm(value)))
        finally:
            workbook.close()
    return ledger


def core_value(row, field):
    value = row[field]
    if blank(value):
        return None
    if field == "date":
        return excel_date(value) or norm(value)
    if field in ("price", "debit") and amount(value) is not None:
        return amount(value)
    return norm(value)


def reconcile_july(ledger):
    variants = {sheet: {} for sheet in ledger.july_ids}
    for row in ledger.records:
        if row["sheet"] in variants:
            key = tuple(core_value(row, field) for field in ("no", "detail"))
            if key in variants[row["sheet"]]:
                raise ValueError("Kunci baris Juli 2025 perlu ditinjau ulang.")
            variants[row["sheet"]][key] = row
    chosen = variants[JULY_TAB]
    review = []
    for sheet, other in variants.items():
        if sheet == JULY_TAB:
            continue
        if chosen.keys() != other.keys():
            raise ValueError("Ada baris Juli 2025 yang belum punya pasangan.")
        for key, row in chosen.items():
            matched = other[key]
            changes = [field for field in CORE_FIELDS if core_value(row, field) != core_value(matched, field)]
            if changes and (changes != ["price"] or key[1] is None):
                raise ValueError("Ada perubahan baris Juli yang perlu ditinjau sebelum cleaning.")
            if core_value(row, "note") != core_value(matched, "note"):
                changes.append("note")
            if core_value(row, "dd") != core_value(matched, "dd"):
                changes.append("dd")
            for field in changes:
                reason = {"price": "juli_harga_berbeda", "note": "juli_keterangan_berbeda",
                          "dd": "juli_dd_berbeda"}[field]
                review.append(review_item(row, reason, matched))
    retained = [row for row in ledger.records if row["period"] != "2025-07" or row["sheet"] == JULY_TAB]
    return retained, review


def normalized_date(value):
    typed = excel_date(value)
    if typed or not isinstance(value, str):
        return typed
    text = value.strip()
    try:
        if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text):
            return date.fromisoformat(text)
        local = re.fullmatch(r"([0-9]{1,2})([./-])([0-9]{1,2})\2([0-9]{4})", text)
        if local:
            day, month, year = map(int, (local[1], local[3], local[4]))
            if day > 12 or day == month:
                return date(year, month, day)
    except ValueError:
        return None
    return None


def payment_dates(value):
    single = normalized_date(value)
    if single:
        return (single,)
    if not isinstance(value, str):
        return ()
    text = norm(value)
    combined = COMBINED_DATES.fullmatch(text)
    if combined:
        month = combined["month"] or MONTHS[combined["name"]]
        try:
            days = (date(int(combined["year"]), int(month), int(day))
                    for day in re.split(SPLIT_DATES, combined["days"]))
            return tuple(sorted(set(days)))
        except ValueError:
            return ()
    parts = re.split(SPLIT_DATES, text)
    if len(parts) > 1:
        dates = [normalized_date(part) for part in parts]
        if all(dates):
            return tuple(sorted(set(dates)))
    return ()


def ledger_payment_dates(row):
    location = row["sheet"], row["block"], row["row"]
    if location in PAYMENT_DATE_CORRECTIONS:
        original, corrected = PAYMENT_DATE_CORRECTIONS[location]
        if payment_dates(row["date"]) != (original,):
            sheet, block, number = location
            raise ValueError(f"Tanggal sumber pada {sheet} {block}{number} perlu dicek ulang.")
        return (corrected,)
    allocation = CROSS_MONTH_RENT_ALLOCATIONS.get(location, {})
    if "date_text" in allocation:
        if norm(row["date"]) != allocation["date_text"]:
            sheet, block, number = location
            raise ValueError(f"Tanggal pembayaran pada {sheet} {block}{number} perlu dicek ulang.")
        return allocation["dates"]
    return payment_dates(row["date"])


def room_code(row, room_codes):
    no = norm(row["no"])
    if no in room_codes:
        return no.upper()
    match = LEGACY_ROOM.match(str(norm(row["detail"])))
    if match:
        prefix = match[1] or row["room_block"]
        if (not prefix and row["sheet"].startswith("SRC-001/") and row["block"] == "A"
                and "2021-12" <= row["period"] <= "2023-11"
                and str(no) == match[2] and 1 <= int(match[2]) <= 19):
            # Kolom NO dan Q pada Feb '24 memasangkan nomor 1–19 dengan A1–A19.
            prefix = "a"
        candidate = f"{prefix}{match[2]}"
        if candidate in room_codes:
            return candidate.upper()
    return ""


def transaction_key(row):
    dates = ledger_payment_dates(row)
    debit = amount(row["debit"])
    if dates and debit is not None and debit > 0 and not blank(row["detail"]):
        return norm(row["no"]), dates, norm(row["detail"]), debit
    return None


def review_item(row, reason, other=None):
    return {
        "pemeriksaan": reason, "sumber_lembar": row["sheet"],
        "kolom_awal_blok": row["block"], "baris": row["row"],
        "pasangan_lembar": "" if other is None else other["sheet"],
        "pasangan_baris": "" if other is None else other["row"],
    }


PAYMENT_FIELDS = (
    "sumber_lembar", "kolom_awal_blok", "baris", "periode_lembar", "kode_kamar",
    "tanggal_pembayaran", "nominal_debit_asli", "nominal_harga_asli", "dd_asli",
    "nominal_alokasi_sewa", "status_alokasi_sewa",
    "periode_tagihan", "nominal_tagihan",
    "tanggal_jatuh_tempo", "status_jatuh_tempo", "status_pembayaran", "status_pelunasan_pemilik",
    "status_pencocokan_excel", "status_persetujuan",
    "id_tagihan", "tanggal_pembayaran_gabungan",
)
REVIEW_FIELDS = (
    "pemeriksaan", "sumber_lembar", "kolom_awal_blok", "baris", "pasangan_lembar", "pasangan_baris",
)


def bill_period(row, dates):
    note = str(norm(row["note"]) or "")
    tagged = re.search(rf"\b(?:sewa|tagihan|periode)\s+(?:bulan\s+)?(?:{MONTH_PATTERN})\s+20\d{{2}}\b", note)
    mentions = {MONTHS[name] for name in re.findall(rf"\b({MONTH_PATTERN})\b", note)}
    if tagged:
        explicit = next(iter(stated_periods(tagged[0])))
        if (stated_periods(note) == {explicit} and mentions == {explicit[5:]}
                and "2021-01" <= explicit <= "2025-12"):
            return explicit
    period = row["period"]
    if (dates and all(day.isoformat()[:7] == period for day in dates)
            and mentions <= {period[5:]} and stated_periods(note) <= {period}
            and not re.search(r"\bbulan\s+(?:lalu|depan|kemarin|berikut(?:nya)?)\b", note)):
        return period
    return ""


def bill_due_date(period, row):
    dd = row["dd"]
    note = str(norm(row["note"]) or "")
    location = row["sheet"], row["block"], row["row"]
    if location in REVIEWED_DUE_DATES:
        original_dd, original_note, due = REVIEWED_DUE_DATES[location]
        if (dd, note, period) != (original_dd, original_note, row["period"]):
            raise ValueError(f"Perubahan jatuh tempo pada {location[0]} {location[1]}{location[2]} perlu dicek ulang.")
        return due
    numeric = amount(dd)
    if isinstance(dd, str) and re.fullmatch(r"\d{1,2}", dd.strip()):
        numeric = Decimal(dd.strip())
    if numeric is None or numeric != numeric.to_integral_value():
        return None
    year, month = map(int, period.split("-"))
    try:
        due = date(year, month, int(numeric))
    except ValueError:
        return None
    if "jatuh tempo" in note:
        numbers = re.findall(r"\d+", note.split("jatuh tempo", 1)[1])
        if numbers and {int(item) for item in numbers} != {due.day}:
            return None
    return due


def bill_key(row, code, period):
    if code:
        return period, code
    return period, row["sheet"], row["block"], norm(row["no"])


def assign_bills(groups, unresolved, review):
    for key, entries in groups.items():
        rows = [entry[0] for entry in entries]
        prices = {amount(row["price"]) for row in rows}
        dates = [day for _, _, payment_days in entries for day in payment_days]
        if (key in unresolved or len(prices) != 1
                or None in prices or next(iter(prices)) <= 0
                or len({norm(row["detail"]) for row in rows}) != 1
                or len(dates) != len(set(dates))):
            review.extend(review_item(row, "tagihan_belum_bisa_dicocokkan") for row in rows)
            continue
        price = next(iter(prices))
        total = sum(payment["nominal_alokasi_sewa"] for _, payment, _ in entries)
        first, primary, _ = entries[0]
        source = first["sheet"], first["block"], first["row"]
        reconciliation = RECONCILED_NET_BILLS.get(source)
        status = "tidak_diketahui"
        if reconciliation:
            listed_price, deduction, reason = reconciliation
            if len(entries) != 1 or price != listed_price or total != price - deduction:
                sheet, block, number = source
                raise ValueError(f"Tagihan bersih pada {sheet} {block}{number} perlu dicek ulang.")
            price -= deduction
            review.append(review_item(first, reason))
        elif total == price:
            status = "lunas"
        elif total < price and (len(dates) > 1 or any(
            STATUS_MARKERS["parsial"].search(str(norm(row["note"]) or "")) for row in rows
        )):
            status = "parsial"
        else:
            review.extend(review_item(row, "selisih_tagihan_perlu_verifikasi") for row in rows)
        due_dates = {bill_due_date(key[0], row) for row in rows}
        due = next(iter(due_dates)) if len(due_dates) == 1 else None
        if due is None:
            review.extend(review_item(row, "dd_perlu_verifikasi") for row in rows)
        suffix = first.get("bill_id_suffix", "")
        bill_id = f"{first['sheet']}:{first['block']}{first['row']}{suffix}"
        for _, payment, _ in entries:
            payment.update(id_tagihan=bill_id, periode_tagihan=key[0],
                           tanggal_jatuh_tempo=due.isoformat() if due else "",
                           status_pencocokan_excel=status)
        primary["nominal_tagihan"] = price


def complete_payment(payment, source):
    sheet, block, number = source
    match_status = payment["status_pencocokan_excel"]
    payment["status_pembayaran"] = payment["status_pelunasan_pemilik"] or match_status
    payment["status_jatuh_tempo"] = "excel" if payment["tanggal_jatuh_tempo"] else "perlu_verifikasi"
    if source in ASSUMED_SPLIT_RENT_ROWS:
        if match_status != "lunas" or not payment["tanggal_jatuh_tempo"]:
            raise ValueError(f"Alokasi asumsi pada {sheet} {block}{number} perlu dicek ulang.")
        payment.update(status_alokasi_sewa="asumsi", status_jatuh_tempo="asumsi",
                       status_pencocokan_excel="asumsi")
    elif source in EXCLUDED_RENT_ROWS:
        if match_status != "tidak_diketahui" or payment["id_tagihan"]:
            raise ValueError(f"Pengecualian sewa pada {sheet} {block}{number} perlu dicek ulang.")
        payment.update(nominal_alokasi_sewa=0, status_alokasi_sewa="dikecualikan",
                       status_jatuh_tempo="tidak_berlaku", status_pencocokan_excel="tidak_berlaku")
    elif number in ASSUMED_RENT_ROWS.get((sheet, block), ()):
        price = payment["nominal_harga_asli"]
        if match_status != "tidak_diketahui" or price is None or price <= 0:
            raise ValueError(f"Nominal asumsi pada {sheet} {block}{number} perlu dicek ulang.")
        rent = min(payment["nominal_debit_asli"], int(price))
        period = ASSUMED_RENT_PERIODS.get(source) or payment["periode_tagihan"] or payment["periode_lembar"]
        payment.update(nominal_alokasi_sewa=rent, status_alokasi_sewa="asumsi", status_pencocokan_excel="asumsi")
        if period != payment["periode_tagihan"]:
            payment.update(periode_tagihan=period, id_tagihan=f"{sheet}:{block}{number}",
                           nominal_tagihan=price, tanggal_jatuh_tempo="", status_jatuh_tempo="perlu_verifikasi")
        if not payment["tanggal_jatuh_tempo"]:
            due = ASSUMED_DUE_DATES.get(payment["id_tagihan"])
            if due is None:
                year, month = map(int, period.split("-"))
                due = date(year, month, int(payment["dd_asli"])).isoformat()
            payment.update(tanggal_jatuh_tempo=due, status_jatuh_tempo="asumsi")
    elif match_status == "tidak_diketahui":
        payment.update(nominal_alokasi_sewa="", status_alokasi_sewa="perlu_verifikasi")
    else:
        payment["status_alokasi_sewa"] = "teralokasi"

    if not payment["tanggal_jatuh_tempo"] and payment["id_tagihan"] in ASSUMED_DUE_DATES:
        payment.update(tanggal_jatuh_tempo=ASSUMED_DUE_DATES[payment["id_tagihan"]], status_jatuh_tempo="asumsi")


def apply_assumed_reconciliations(payments, retained, review, stats):
    locations = {D5_NOVEMBER_DP, D5_DECEMBER_PAYMENT, D3_MAY_DP, D3_JUNE_PAYMENT}
    records = {(r["sheet"], r["block"], r["row"]): r for r in retained
               if (r["sheet"], r["block"], r["row"]) in locations}
    exported = {(p["sumber_lembar"], p["kolom_awal_blok"], p["baris"]): p for p in payments
                if (p["sumber_lembar"], p["kolom_awal_blok"], p["baris"]) in locations}

    if D5_NOVEMBER_DP in exported and D5_DECEMBER_PAYMENT in exported:
        dp, december = exported[D5_NOVEMBER_DP], exported[D5_DECEMBER_PAYMENT]
        dp_note = str(norm(records[D5_NOVEMBER_DP]["note"]) or "")
        december_note = str(norm(records[D5_DECEMBER_PAYMENT]["note"]) or "")
        if (dp["kode_kamar"] != "D8" or dp["tanggal_pembayaran"] != "2024-11-27"
                or dp["nominal_debit_asli"] != 200_000 or dp["id_tagihan"]
                or december["kode_kamar"] != "D5" or december["periode_tagihan"] != "2024-12"
                or not december["id_tagihan"] or dp["status_alokasi_sewa"] != "dikecualikan"
                or december["nominal_tagihan"] != 1_400_000 or december["nominal_alokasi_sewa"] != 1_300_000
                or "dp 200k" not in dp_note or "dp 200k" not in december_note or "27 nov" not in december_note):
            raise ValueError("Asumsi pemakaian DP D8 untuk D5 pada SRC-001/36 A85 perlu dicek ulang.")
        dp.update(kode_kamar="D5", id_tagihan=december["id_tagihan"], periode_tagihan=december["periode_tagihan"],
                  tanggal_jatuh_tempo=december["tanggal_jatuh_tempo"], status_jatuh_tempo="asumsi",
                  nominal_alokasi_sewa=100_000, status_alokasi_sewa="asumsi", status_pencocokan_excel="asumsi")
        review.append(review_item(records[D5_NOVEMBER_DP], "separuh_dp_diasumsikan_untuk_sewa_d5",
                                  records[D5_DECEMBER_PAYMENT]))

    if D3_MAY_DP in exported and D3_JUNE_PAYMENT in records:
        dp, june = exported[D3_MAY_DP], records[D3_JUNE_PAYMENT]
        listed_price, debit = amount(june["price"]), amount(june["debit"])
        refund = amount(june.get("deposit_refund"))
        if (D3_JUNE_PAYMENT in exported or dp["kode_kamar"] != "D3" or dp["periode_tagihan"] != "2025-06"
                or dp["tanggal_pembayaran"] != "2025-05-29" or dp["nominal_alokasi_sewa"] != 500_000
                or dp["nominal_tagihan"] != 1_400_000
                or norm(june["no"]) != "d3" or norm(june["date"]) != "3, (19 & 30) jun"
                or str(june["dd"]).strip() != "5 30" or "dp nya di bln may 500rb" not in str(norm(june["note"]))
                or (listed_price, debit, refund) != (1_400_000, 2_700_000, 900_000)):
            raise ValueError("Asumsi pembagian sewa D3 pada SRC-001/43 A113 perlu dicek ulang.")

        # Rp900.000 diasumsikan mencakup setengah sewa dan pengembalian deposit Rp200.000.
        advance = dp["nominal_alokasi_sewa"]
        first_net_rent = advance + 1_100_000 - int(refund)
        dp["nominal_tagihan"] = first_net_rent
        remaining_first_rent = first_net_rent - advance
        second_rent = int(debit) - advance - 1_100_000
        june_source = dict(dp, sumber_lembar=june["sheet"], kolom_awal_blok=june["block"], baris=june["row"],
                           periode_lembar=june["period"])
        payments.append(dict(june_source, tanggal_pembayaran="2025-06-03", tanggal_pembayaran_gabungan="",
                             nominal_debit_asli=int(debit), nominal_harga_asli=listed_price, dd_asli=june["dd"],
                             nominal_tagihan="", nominal_alokasi_sewa=remaining_first_rent))
        payments.append(dict(june_source, id_tagihan="SRC-001/43:A113-baru", tanggal_pembayaran="",
                             tanggal_pembayaran_gabungan="2025-06-19|2025-06-30", tanggal_jatuh_tempo="2025-06-30",
                             nominal_tagihan=second_rent, nominal_alokasi_sewa=second_rent))
        review.append(review_item(june, "dua_sewa_d3_diasumsikan_setelah_refund_dan_dp", records[D3_MAY_DP]))
        review.append(review_item(june, "dp_mei_tercatat_ulang_di_debit_juni", records[D3_MAY_DP]))
        stats["baris_ditahan"] -= 1
        stats["baris_dipulihkan_dengan_asumsi"] += 1


def clean_ledger(ledger):
    retained, review = reconcile_july(ledger)
    review.extend(review_item(row, "judul_periode_dikoreksi_dari_rekap")
                  for row in ledger.period_corrections)
    retained_tabs = {row["sheet"] for row in retained}
    review.extend(review_item(row, "debit_tanpa_nomor_kode") for row in ledger.uncoded
                  if row["sheet"] in retained_tabs)
    groups = defaultdict(list)
    for row in retained:
        key = transaction_key(row)
        if key:
            no, dates, detail, debit = key
            for day in dates:
                groups[no, day, detail, debit].append(row)
    duplicate_rows = {}
    for matches in groups.values():
        if len(matches) > 1:
            first, second = matches[:2]
            for row in matches:
                duplicate_rows[row["sheet"], row["block"], row["row"]] = second if row is first else first

    payments = []
    bill_groups = defaultdict(list)
    unresolved_bills = set()
    stats = Counter(baris_awal=len(ledger.records), setelah_pilih_juli=len(retained))
    for row in retained:
        location = row["sheet"], row["block"], row["row"]
        dates = ledger_payment_dates(row)
        period_dates = dates
        if location in PAYMENT_DATE_CORRECTIONS:
            # Pertahankan dasar asumsi periode dan alokasi dari hasil tinjauan sebelumnya.
            period_dates = (PAYMENT_DATE_CORRECTIONS[location][0],)
            review.append(review_item(row, "tahun_tanggal_pembayaran_dikoreksi"))
        debit = amount(row["debit"])
        price = amount(row["price"])
        detail = str(norm(row["detail"]) or "")
        note = str(norm(row["note"]) or "")
        code = room_code(row, ledger.room_codes)
        period = bill_period(row, period_dates)
        other = duplicate_rows.get(location)
        stats["tanggal_teks_terbaca"] += int(bool(dates and isinstance(row["date"], str)))

        confirmed_deposit = location == CONFIRMED_DEPOSIT_ROW
        excel_deposit = location in EXCEL_DEPOSIT_ROWS
        occupant_change = OCCUPANT_CHANGES.get(location)
        adjustment = RENT_DEBIT_ADJUSTMENTS.get(location)
        cross_month = CROSS_MONTH_RENT_ALLOCATIONS.get(location)
        reviewed_price = REVIEWED_RENT_PRICES.get(location)
        rent_split = REVIEWED_RENT_SPLITS.get(location)
        if (price and debit and price > 0 and debit > 0 and price != debit
                and not (confirmed_deposit or excel_deposit or occupant_change or adjustment
                         or cross_month or reviewed_price or rent_split)):
            review.append(review_item(row, "harga_berbeda_dari_debit"))
        if re.search(r"\bjatuh\s+tempo\b", note):
            review.append(review_item(row, "cek_jatuh_tempo"))
        if any(pattern.search(note) for pattern in STATUS_MARKERS.values()):
            review.append(review_item(row, "cek_status_dari_catatan"))

        blockers = []
        if not dates:
            blockers.append("tanggal_kosong" if blank(row["date"]) else "tanggal_ambigu")
        elif any(not 2021 <= day.year <= 2025 for day in dates):
            blockers.append("tanggal_di_luar_cakupan")
        if debit is None:
            blockers.append("debit_kosong" if blank(row["debit"]) else "debit_bukan_angka")
        elif debit <= 0 or debit != debit.to_integral_value():
            blockers.append("debit_nol_negatif_atau_pecahan")
        if not detail or not (code or detail.startswith("kamar kos #")):
            blockers.append("konteks_sewa_belum_jelas")
        non_rent_note = note
        separate_fragment = cross_month.get("separate_note_fragment") if cross_month else None
        if separate_fragment:
            # Hanya abaikan keterangan komponen yang sudah dipisahkan pada baris tinjauan ini.
            if separate_fragment not in note:
                sheet, block, number = location
                raise ValueError(f"Keterangan komponen pembayaran pada {sheet} {block}{number} perlu dicek ulang.")
            non_rent_note = note.replace(separate_fragment, "", 1)
        if location == JULY_2024_A9:
            # J32 memakai frasa ini untuk kredit refund penghuni sebelumnya di H32.
            non_rent_note = note.removeprefix("refound deposit ")
        if location == REVIEWED_LATE_FEE_ROW:
            non_rent_note, matches = re.subn(r"\bdenda\s+300\s*rb\b", "", non_rent_note, count=1)
            if matches != 1:
                raise ValueError("Keterangan denda pada SRC-002/3 A95 perlu dicek ulang.")
        if NON_RENT.search(f"{detail} {non_rent_note}"):
            blockers.append("cek_campuran_nonsewa_atau_modal")
        if re.search(r"\b(?:pembayaran|transaksi)\s+ditolak\b", note):
            blockers.append("cek_pembayaran_ditolak")
        if other:
            blockers.append("kandidat_duplikat")
        for reason in blockers:
            stats[reason] += 1
            review.append(review_item(row, reason, other if reason == "kandidat_duplikat" else None))
        if blockers:
            if debit and debit > 0:
                unresolved_bills.add(bill_key(row, code, period or row["period"]))
            stats["baris_ditahan"] += 1
            continue

        original_debit = int(debit)
        original_price = price
        original_dd = row["dd"]
        if row["row"] in REVIEWED_SHEET_BILL_ROWS.get(location[:2], ()):
            due = bill_due_date(row["period"], row)
            if (not code or price is None or debit != price or len(dates) != 1 or due is None
                    or dates[0].isoformat()[:7] == row["period"] or abs((dates[0] - due).days) > 7):
                sheet, block, number = location
                raise ValueError(f"Periode tagihan pada {sheet} {block}{number} perlu dicek ulang.")
            period = row["period"]
            review.append(review_item(row, "periode_tagihan_dicocokkan_dengan_tab_pembanding"))
        elif location in REVIEWED_BILL_PERIOD_ROWS:
            period = row["period"]
            review.append(review_item(row, "periode_tagihan_dicocokkan_dengan_tab_pembanding"))

        if reviewed_price:
            listed_price, billed_price, reason = reviewed_price
            excluded = adjustment[0] if adjustment else 0
            if price != listed_price or debit != billed_price + excluded:
                sheet, block, number = location
                raise ValueError(f"Tarif sewa pada {sheet} {block}{number} perlu dicek ulang.")
            row = dict(row, price=billed_price)
            price = billed_price
            period = row["period"]
            review.append(review_item(row, reason))

        if not code:
            stats["kode_kamar_kosong"] += 1
            review.append(review_item(row, "kode_kamar_belum_dipastikan"))
        if any(day.isoformat()[:7] != row["period"] for day in dates):
            stats["tanggal_lintas_bulan"] += 1
            review.append(review_item(row, "cek_periode_tagihan_lintas_bulan"))
        if len(dates) > 1 and not (occupant_change or rent_split or cross_month):
            stats["pembayaran_gabungan"] += 1
            review.append(review_item(row, "tanggal_gabungan_satu_debit"))
        if occupant_change:
            previous_rent = occupant_change["previous_rent"]
            current_rent = occupant_change["current_rent"]
            deposit = occupant_change["deposit"]
            expected_dates = occupant_change["dates"]
            source_dd = "".join(str(row["dd"]).split())
            if (dates != expected_dates or period != expected_dates[0].isoformat()[:7]
                    or price != current_rent or debit != previous_rent + current_rent + deposit
                    or source_dd != occupant_change["source_dd"]):
                sheet, block, number = location
                raise ValueError(f"Rincian pergantian penghuni pada {sheet} {block}{number} perlu dicek ulang.")
            debit -= previous_rent + deposit
            review.append(review_item(row, "debit_dipisah_per_penghuni"))
            review.extend(review_item(row, reason) for reason in occupant_change.get("review_reasons", ()))
        elif confirmed_deposit:
            # Pemilik mengonfirmasi DP di J64 sebagai deposit. Cek ke angka Excel.
            dp = re.search(r"\bdp\s*(\d+)\s*(?:rb|ribu|k)\b", note)
            if not dp or price is None or price <= 0 or debit - price != int(dp[1]) * 1000:
                raise ValueError("Rincian sewa dan deposit pada SRC-001/37 A64 perlu dicek ulang.")
            debit = price
            review.append(review_item(row, "deposit_dipisahkan_sesuai_konfirmasi_pemilik"))
        elif excel_deposit:
            deposit = amount(row.get("deposit_amount"))
            if (deposit != 200_000 or price is None or price <= 0 or debit - price != deposit
                    or excel_date(row.get("deposit_date")) not in dates or row.get("air_amounts") != (0, 0)):
                sheet, block, number = location
                raise ValueError(f"Rincian sewa dan deposit pada {sheet} {block}{number} perlu dicek ulang.")
            debit = price
            review.append(review_item(row, "deposit_dipisahkan_berdasarkan_bukti_excel"))
        elif adjustment is not None:
            non_rent_amount, *reasons = adjustment
            if price is None or price <= 0 or debit - price != non_rent_amount:
                sheet, block, number = location
                raise ValueError(f"Penyesuaian debit pada {sheet} {block}{number} perlu dicek ulang.")
            debit -= non_rent_amount
            review.extend(review_item(row, reason) for reason in reasons)
            if location in (REVIEWED_LATE_FEE_ROW, REVIEWED_C11_DEPOSIT_ROW):
                # C4: DATE mendahului DD, tetapi J95 menyebut telat satu minggu.
                # C11: tanggal 6 cocok dengan pembayaran rutin November, sebelum tanggal masuk Oktober.
                row = dict(row, dd=None)
        source_id = row["sheet"].split("/", 1)[0]
        payment = {
            "sumber_lembar": row["sheet"], "kolom_awal_blok": row["block"], "baris": row["row"],
            "periode_lembar": row["period"], "kode_kamar": code,
            "tanggal_pembayaran": dates[0].isoformat() if len(dates) == 1 else "",
            "nominal_debit_asli": original_debit, "nominal_harga_asli": original_price,
            "dd_asli": original_dd, "nominal_alokasi_sewa": int(debit),
            "periode_tagihan": "", "nominal_tagihan": "", "tanggal_jatuh_tempo": "",
            "status_pencocokan_excel": "tidak_diketahui",
            "status_pelunasan_pemilik": "lunas" if source_id in OWNER_CONFIRMED_PAID_SOURCES else "",
            "status_persetujuan": "disetujui",
            "id_tagihan": "", "tanggal_pembayaran_gabungan": "|".join(day.isoformat() for day in dates)
            if len(dates) > 1 else "",
        }
        if rent_split:
            parts = rent_split["parts"]
            unallocated = rent_split.get("unallocated", 0)
            if (dates != tuple(sorted({paid_on for paid_on, _, _, _ in parts}))
                    or price != rent_split["price"]
                    or debit != unallocated + sum(rent for _, _, rent, _ in parts)):
                sheet, block, number = location
                raise ValueError(f"Rincian perpanjangan pada {sheet} {block}{number} perlu dicek ulang.")
            review.append(review_item(row, rent_split.get("review_reason", "sewa_dibagi_berdasarkan_perpanjangan")))
            if unallocated:
                review.append(review_item(row, "bagian_debit_belum_teralokasi"))
            for index, (paid_on, billing_period, rent, due_day) in enumerate(parts):
                allocated = dict(payment, tanggal_pembayaran=paid_on.isoformat(),
                                 nominal_alokasi_sewa=rent, tanggal_pembayaran_gabungan="")
                bill_row = dict(row, price=rent, dd=due_day)
                key = bill_key(row, code, billing_period)
                if index:
                    bill_row["bill_id_suffix"] = "-perpanjangan"
                    key = (*key, location, "perpanjangan")
                payments.append(allocated)
                bill_groups[key].append((bill_row, allocated, (paid_on,)))
            continue
        if cross_month:
            parts = cross_month["parts"]
            deposit = cross_month.get("deposit", 0)
            qris = cross_month.get("qris", 0)
            unallocated = cross_month.get("unallocated", 0)
            expected_dates = cross_month.get("dates", (cross_month.get("date"),))
            if (code != cross_month["room"] or dates != expected_dates or len(dates) not in (1, len(parts))
                    or price != cross_month["price"]
                    or debit != deposit + qris + unallocated + sum(rent for _, rent, _ in parts)):
                sheet, block, number = location
                raise ValueError(f"Alokasi sewa lintas bulan pada {sheet} {block}{number} perlu dicek ulang.")
            review.append(review_item(row, "sewa_lintas_bulan_dialokasikan_berdasarkan_keterangan"))
            if deposit:
                review.append(review_item(row, "deposit_dipisahkan_berdasarkan_bukti_excel"))
            if qris:
                review.append(review_item(row, "kode_unik_qris_dipisahkan"))
            if unallocated:
                review.append(review_item(row, "bagian_debit_belum_teralokasi"))
            bill_prices = cross_month.get("bill_prices", {})
            for index, (billing_period, rent, due_day) in enumerate(parts):
                paid_on = dates[index] if len(dates) > 1 else dates[0]
                allocated = dict(payment, nominal_alokasi_sewa=rent,
                                 tanggal_pembayaran=paid_on.isoformat(), tanggal_pembayaran_gabungan="")
                bill_row = dict(row, price=bill_prices.get(billing_period, row["price"]), dd=due_day)
                if index:
                    bill_row["bill_id_suffix"] = f"-{billing_period}"
                payments.append(allocated)
                bill_groups[bill_key(row, code, billing_period)].append((bill_row, allocated, (paid_on,)))
            continue
        if occupant_change:
            previous_payment = dict(payment, tanggal_pembayaran=dates[0].isoformat(),
                                    nominal_alokasi_sewa=previous_rent, tanggal_pembayaran_gabungan="")
            previous_bill = dict(row, price=previous_rent,
                                 dd=occupant_change["previous_dd"], bill_id_suffix="-lama")
            previous_key = (*bill_key(row, code, period), "penghuni_lama")
            bill_groups[previous_key].append((previous_bill, previous_payment, dates[:1]))
            payments.append(previous_payment)
            dates = dates[1:]
            payment.update(tanggal_pembayaran=dates[0].isoformat(), tanggal_pembayaran_gabungan="")
            row = dict(row, dd=occupant_change["current_dd"])
        payments.append(payment)
        if period:
            bill_groups[bill_key(row, code, period)].append((row, payment, dates))
        else:
            unresolved_bills.add(bill_key(row, code, row["period"]))
            review.append(review_item(row, "periode_tagihan_belum_pasti"))
    assign_bills(bill_groups, unresolved_bills, review)
    for payment in payments:
        complete_payment(payment, (payment["sumber_lembar"], payment["kolom_awal_blok"], payment["baris"]))
    apply_assumed_reconciliations(payments, retained, review, stats)
    exported_sources = set()
    completion_reviews = {}
    for payment in payments:
        source = payment["sumber_lembar"], payment["kolom_awal_blok"], payment["baris"]
        if source in exported_sources:
            payment["nominal_debit_asli"] = ""
            payment["nominal_harga_asli"] = ""
            payment["dd_asli"] = ""
        exported_sources.add(source)
        for reason, applied in (
            ("alokasi_sewa_asumsi", payment["status_alokasi_sewa"] == "asumsi"),
            ("debit_dikecualikan_dari_sewa", payment["status_alokasi_sewa"] == "dikecualikan"),
            ("jatuh_tempo_asumsi", payment["status_jatuh_tempo"] == "asumsi"),
        ):
            if applied:
                sheet, block, number = source
                completion_reviews[source, reason] = review_item(
                    {"sheet": sheet, "block": block, "row": number}, reason)
    review.extend(completion_reviews.values())
    return payments, review, stats


def write_csv(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = NamedTemporaryFile(mode="w", encoding="utf-8", newline="", dir=path.parent, delete=False)
    tmp = Path(temporary.name)
    try:
        with temporary as output:
            writer = csv.DictWriter(output, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def main():
    ledger = load_ledger(REPO / "data/raw")
    payments, review, stats = clean_ledger(ledger)
    write_csv(REPO / "data/interim/cleaning_review.csv", REVIEW_FIELDS, review)
    write_csv(REPO / "data/processed/payments_clean.csv", PAYMENT_FIELDS, payments)
    print(f"Baris hasil cleaning: {len(payments)}. Tanda cek privat: {len(review)}.")
    for label, count in sorted(stats.items()):
        print(f"{label}: {count}")


if __name__ == "__main__":
    main()
