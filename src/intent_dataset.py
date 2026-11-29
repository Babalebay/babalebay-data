"""Validasi CSV intent sebelum diserahkan lewat kanal privat."""

import argparse
from collections import Counter
import csv
from difflib import SequenceMatcher
from itertools import combinations
from pathlib import Path
import re
import unicodedata


FIELDS = ("id", "text", "intent", "group_id", "split")
LABELS = (
    "check_payment_status", "check_due_date", "check_outstanding_payment",
    "payment_summary", "out_of_scope",
)
SPLITS = ("train", "validation", "test")
MONTHS = frozenset(
    "januari februari maret april mei juni juli agustus september oktober november desember".split()
)


def normalized_text(text):
    return " ".join(re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", text).casefold()))


def template_key(normalized):
    return " ".join(
        "bulan" if word in MONTHS else re.sub(r"\d+", "angka", word)
        for word in normalized.split()
    )


def read_splits(directory):
    rows = []
    for split in SPLITS:
        path = directory / f"{split}.csv"
        with path.open(encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source, strict=True)
            if tuple(reader.fieldnames or ()) != FIELDS:
                raise ValueError(f"Header {path.name} tidak sesuai skema AE.")
            for row in reader:
                if None in row or any(value is None or not value.strip() for value in row.values()):
                    raise ValueError(f"Kolom kosong atau jumlah kolom salah di {path.name}:{reader.line_num}.")
                if row["intent"] not in LABELS or row["split"] != split:
                    raise ValueError(f"Intent atau split tidak valid di {path.name}:{reader.line_num}.")
                rows.append(row)
    return rows


def validate(directory):
    rows = read_splits(directory)
    ids, texts, templates, groups = set(), {}, {}, {}
    counts = Counter()
    issues = []
    comparisons = []
    for row in rows:
        row_id, split = row["id"], row["split"]
        if row_id in ids:
            issues.append(f"ID ganda {row_id}.")
        ids.add(row_id)
        normalized = normalized_text(row["text"])
        if not normalized:
            issues.append(f"Tidak ada kata pada {row_id}.")
        if normalized in texts:
            issues.append(f"Teks ganda pada {texts[normalized]} dan {row_id}.")
        texts[normalized] = row_id
        previous = groups.setdefault(row["group_id"], split)
        if previous != split:
            issues.append(f"Kelompok {row['group_id']} muncul di {previous} dan {split}.")
        template = template_key(normalized)
        other_id, other_split = templates.setdefault(template, (row_id, split))
        if other_split != split:
            issues.append(f"Templat lintas split pada {other_id} dan {row_id}.")
        comparisons.append((row_id, split, template, Counter(template.split())))
        counts[split, row["intent"]] += 1

    for split in SPLITS:
        for label in LABELS:
            count = counts[split, label]
            if count == 0 or (split == "test" and count != 20):
                issues.append(f"Jumlah {label} di {split} tidak sesuai ({count}).")

    for (left, left_split, a, left_words), (right, right_split, b, right_words) in combinations(comparisons, 2):
        if left_split == right_split or a == b or not a or not b:
            continue
        match = SequenceMatcher(None, a, b, autojunk=False)
        similar_text = match.quick_ratio() >= 0.87 and match.ratio() >= 0.87
        word_overlap = sum((left_words & right_words).values()) / sum((left_words | right_words).values())
        if similar_text or word_overlap >= 0.8:
            issues.append(f"Tinjau teks mirip lintas split pada {left} dan {right}.")
    return counts, len(groups), issues


def main():
    default = Path(__file__).resolve().parents[1] / "data/intent"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", type=Path, default=default)
    args = parser.parse_args()
    try:
        counts, groups, issues = validate(args.directory)
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"{error}\n")
    if issues:
        parser.exit(1, "\n".join(issues) + "\n")
    for split in SPLITS:
        print(split, {label: counts[split, label] for label in LABELS})
    print(f"{sum(counts.values())} pertanyaan dan {groups} kelompok lolos validasi.")


if __name__ == "__main__":
    main()
