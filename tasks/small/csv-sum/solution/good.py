import csv


def sum_amount(path):
    total = 0.0
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            try:
                total += float(row["amount"])
            except (ValueError, TypeError, KeyError):
                continue
    return total
