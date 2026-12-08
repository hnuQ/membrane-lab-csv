"""Offline summary of membrane filtration trials from a CSV file."""
import argparse
import csv
from collections import defaultdict
from math import isfinite
from statistics import mean, stdev

FIELDS = ("sample", "area_cm2", "volume_ml", "duration_min", "feed_mg_l", "permeate_mg_l")


def read_trials(stream):
    reader = csv.DictReader(stream)
    if not reader.fieldnames or not set(FIELDS).issubset(reader.fieldnames):
        raise ValueError("required columns: " + ", ".join(FIELDS))
    if len(set(reader.fieldnames)) != len(reader.fieldnames):
        raise ValueError("duplicate column names")
    for row in reader:
        try:
            sample = row["sample"].strip()
            area, volume, duration, feed, permeate = (float(row[k]) for k in FIELDS[1:])
            if not sample or not all(map(isfinite, (area, volume, duration, feed, permeate))):
                raise ValueError("sample name and finite measurements are required")
            if min(area, duration, feed) <= 0 or min(volume, permeate) < 0:
                raise ValueError("area, duration and feed must be positive; other values cannot be negative")
            flux = (volume / 1000) / (area / 10000) / (duration / 60)
            rejection = 100 * (1 - permeate / feed)
            if not isfinite(flux) or not isfinite(rejection):
                raise ValueError("calculated value is not finite")
        except (ValueError, AttributeError, TypeError, ArithmeticError) as exc:
            raise ValueError(f"CSV line {reader.line_num}: {exc}") from exc
        yield sample, flux, rejection


def summarize(trials):
    groups = defaultdict(list)
    for sample, flux, rejection in trials:
        groups[sample].append((flux, rejection))
    if not groups:
        raise ValueError("no trials in CSV")
    for sample, pairs in sorted(groups.items()):
        fluxes, rejections = zip(*pairs)
        n = len(pairs)
        yield (sample, n, round(mean(fluxes), 3), round(stdev(fluxes), 3) if n > 1 else "",
               round(mean(rejections), 3), round(stdev(rejections), 3) if n > 1 else "")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="trial CSV")
    parser.add_argument("-o", "--output", required=True, help="new summary CSV; never overwrites")
    args = parser.parse_args(argv)
    try:
        with open(args.input, encoding="utf-8-sig", newline="") as stream:
            rows = list(summarize(read_trials(stream)))
        with open(args.output, "x", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(("sample", "n", "flux_mean_lmh", "flux_sd_lmh",
                             "rejection_mean_pct", "rejection_sd_pct"))
            writer.writerows(rows)
    except (ValueError, OSError) as exc:
        parser.exit(1, f"error: {exc}\n")


if __name__ == "__main__":
    main()
