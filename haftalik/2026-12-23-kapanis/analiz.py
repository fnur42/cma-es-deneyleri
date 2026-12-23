"""İşlev bazında pilot farkları ve iki karar sıklığının eşlenmiş karşılaştırması."""
import argparse
import csv
from collections import defaultdict
from pathlib import Path
from statistics import median


def read_runs(path):
    with path.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    keys = {(row["ornek"], row["islev"], row["tohum"], row["topluluk"], row["yontem"])
            for row in rows}
    if len(keys) != len(rows) or len(rows) != 480:
        raise ValueError("Eksik veya yinelenen koşu satırı.")
    return rows


def compare(frequent, sparse, output):
    groups = defaultdict(list)
    for interval, rows in ((5, frequent), (25, sparse)):
        for row in rows:
            for function in (row["islev"], "tumu"):
                key = (interval, row["ornek"], function, row["yontem"])
                groups[key].append(row)
    with output.open("x", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow("aralik ornek islev yontem kayit zarar hedef medyan_csa_farki kabul aday firsat".split())
        for key, rows in sorted(groups.items()):
            writer.writerow([*key, len(rows), sum(row["csa_zarar"] == "True" for row in rows),
                             sum(bool(row["hedefe_ilk_ulasim"]) for row in rows),
                             median(float(row["csa_farki"]) for row in rows),
                             *[sum(int(row[field]) for row in rows) for field in ("kabul", "aday", "firsat")]])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frequent", type=Path)
    parser.add_argument("sparse", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    compare(read_runs(args.frequent), read_runs(args.sparse), args.output)
