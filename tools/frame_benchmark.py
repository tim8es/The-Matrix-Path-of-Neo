"""Compare frame-time CSV exports. Input column is explicit, in milliseconds."""
import argparse
import csv
import json
import math
from pathlib import Path
import statistics
import sys


def percentile(values, fraction):
    ordered = sorted(values)
    return ordered[max(0, math.ceil(len(ordered) * fraction) - 1)]


def summarize(path, column):
    with Path(path).open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or column not in reader.fieldnames:
            raise ValueError(f"missing frame time column: {column}")
        values = []
        for line, row in enumerate(reader, start=2):
            try:
                value = float(row[column])
            except (TypeError, ValueError) as exc:
                raise ValueError(f"invalid frame time at row {line}") from exc
            if not math.isfinite(value) or value <= 0:
                raise ValueError(f"invalid frame time at row {line}")
            values.append(value)
    if len(values) < 2:
        raise ValueError("at least two frames required")
    return {"frames": len(values), "duration_ms": sum(values),
            "average_fps": 1000 / statistics.mean(values),
            "median_ms": statistics.median(values),
            "p95_ms": percentile(values, .95),
            "p99_ms": percentile(values, .99),
            "over_16_667_ms": sum(v > 1000/60 for v in values) / len(values)}


def compare(baseline, modified, column):
    a, b = summarize(baseline, column), summarize(modified, column)
    return {"baseline": a, "modified": b,
            "p95_change_pct": 100 * (b["p95_ms"] / a["p95_ms"] - 1),
            "modified_p95_within_60fps_budget": b["p95_ms"] <= 1000/60,
            "matched_workload_verified": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("modified", type=Path)
    parser.add_argument("--column", required=True, help="frame interval in milliseconds")
    args = parser.parse_args(argv)
    try:
        print(json.dumps(compare(args.baseline, args.modified, args.column), indent=2))
        return 0
    except (OSError, ValueError) as exc:
        print(f"Benchmark failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
