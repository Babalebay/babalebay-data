"""Baca dan bersihkan register penerimaan Kos Babalebay dari Excel privat."""

from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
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
ROOM_TABS = {"SRC-001": (51, 52), "SRC-002": (22, 23)}
JULY_TAB = "SRC-001/45"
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


@dataclass
class Ledger:
    records: list
    uncoded: list
    skipped: dict
    coverage: Counter
    july_ids: list
    room_codes: set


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


def read_month(sheet, source, sheet_no, period, ledger):
    sheet_id = f"{source}/{sheet_no}"
    if period == "2025-07":
        ledger.july_ids.append(sheet_id)
    anchors = (2, 15) if source == "SRC-001" and sheet_no in (13, 14) else (2,)
    ledger.coverage[source, "lembar"] += 1
    note_columns = {}
    room_blocks = {}
    started = Counter()
    for row_no, row in enumerate(sheet.iter_rows(max_col=24, values_only=True), 1):
        for anchor in anchors:
            if started[anchor] >= 2:
                continue
            if is_header(row, anchor):
                started[anchor] += 1
                if started[anchor] == 1:
                    note_columns[anchor] = next(
                        (i for i in range(anchor + 5, anchor + 9)
                         if norm(row[i]) == "keterangan"), None)
                    ledger.coverage[source, "blok"] += 1
                continue
            if started[anchor] != 1:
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
            ledger.records.append({
                **location, "source": source, "period": period, "no": no, "date": tx_date,
                "detail": detail, "price": price, "debit": debit, "note": note,
                "room_block": room_blocks.get(anchor, ""),
            })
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
            for field in changes:
                reason = "juli_harga_berbeda" if field == "price" else "juli_keterangan_berbeda"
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


def room_code(row, room_codes):
    no = norm(row["no"])
    if no in room_codes:
        return no.upper()
    match = LEGACY_ROOM.match(str(norm(row["detail"])))
    if match:
        prefix = match[1] or row["room_block"]
        candidate = f"{prefix}{match[2]}"
        if candidate in room_codes:
            return candidate.upper()
    return ""


def transaction_key(row):
    paid_on = normalized_date(row["date"])
    debit = amount(row["debit"])
    if paid_on and debit is not None and debit > 0 and not blank(row["detail"]):
        return norm(row["no"]), paid_on, norm(row["detail"]), debit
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
    "tanggal_pembayaran", "nominal_pembayaran", "periode_tagihan", "nominal_tagihan",
    "tanggal_jatuh_tempo", "status_pembayaran", "status_persetujuan",
)
REVIEW_FIELDS = (
    "pemeriksaan", "sumber_lembar", "kolom_awal_blok", "baris", "pasangan_lembar", "pasangan_baris",
)


def clean_ledger(ledger):
    retained, review = reconcile_july(ledger)
    retained_tabs = {row["sheet"] for row in retained}
    review.extend(review_item(row, "debit_tanpa_nomor_kode") for row in ledger.uncoded
                  if row["sheet"] in retained_tabs)
    groups = defaultdict(list)
    for row in retained:
        key = transaction_key(row)
        if key:
            groups[key].append(row)
    duplicate_rows = {}
    for matches in groups.values():
        if len(matches) > 1:
            first, second = matches[:2]
            for row in matches:
                duplicate_rows[row["sheet"], row["block"], row["row"]] = second if row is first else first

    payments = []
    stats = Counter(baris_awal=len(ledger.records), setelah_pilih_juli=len(retained))
    for row in retained:
        paid_on = normalized_date(row["date"])
        debit = amount(row["debit"])
        price = amount(row["price"])
        detail = str(norm(row["detail"]) or "")
        note = str(norm(row["note"]) or "")
        code = room_code(row, ledger.room_codes)
        other = duplicate_rows.get((row["sheet"], row["block"], row["row"]))
        stats["tanggal_teks_terbaca"] += int(bool(paid_on and isinstance(row["date"], str)))

        # Harga dan catatan status membantu review, sedangkan bukti tagihan
        # dan persetujuan tetap diperlukan untuk mengisi status.
        if price and debit and price > 0 and debit > 0 and price != debit:
            review.append(review_item(row, "harga_berbeda_dari_debit"))
        if re.search(r"\bjatuh\s+tempo\b", note):
            review.append(review_item(row, "cek_jatuh_tempo"))
        if any(pattern.search(note) for pattern in STATUS_MARKERS.values()):
            review.append(review_item(row, "cek_status_dari_catatan"))

        blockers = []
        if paid_on is None:
            blockers.append("tanggal_kosong" if blank(row["date"]) else "tanggal_ambigu")
        elif not 2021 <= paid_on.year <= 2025:
            blockers.append("tanggal_di_luar_cakupan")
        if debit is None:
            blockers.append("debit_kosong" if blank(row["debit"]) else "debit_bukan_angka")
        elif debit <= 0 or debit != debit.to_integral_value():
            blockers.append("debit_nol_negatif_atau_pecahan")
        if not detail or not (code or detail.startswith("kamar kos #")):
            blockers.append("konteks_sewa_belum_jelas")
        if NON_RENT.search(f"{detail} {note}"):
            blockers.append("cek_campuran_nonsewa_atau_modal")
        if other:
            blockers.append("kandidat_duplikat")
        for reason in blockers:
            stats[reason] += 1
            review.append(review_item(row, reason, other if reason == "kandidat_duplikat" else None))
        if blockers:
            stats["baris_ditahan"] += 1
            continue

        if not code:
            stats["kode_kamar_kosong"] += 1
            review.append(review_item(row, "kode_kamar_belum_dipastikan"))
        if paid_on.isoformat()[:7] != row["period"]:
            stats["tanggal_lintas_bulan"] += 1
            review.append(review_item(row, "cek_periode_tagihan_lintas_bulan"))
        payments.append({
            "sumber_lembar": row["sheet"], "kolom_awal_blok": row["block"], "baris": row["row"],
            "periode_lembar": row["period"], "kode_kamar": code,
            "tanggal_pembayaran": paid_on.isoformat(), "nominal_pembayaran": int(debit),
            "periode_tagihan": "", "nominal_tagihan": "", "tanggal_jatuh_tempo": "",
            "status_pembayaran": "tidak_diketahui", "status_persetujuan": "tidak_diketahui",
        })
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
