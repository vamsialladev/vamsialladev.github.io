"""Summarise repeated Lighthouse runs: the median run per page, plus every run.

Usage: python scripts/lighthouse_median.py REPORT_DIR [--summary FILE]

REPORT_DIR holds JSON reports named <label>__<page>__<n>.json (Lighthouse CLI
--output=json). The median run is the run with the median performance score,
as Lighthouse recommends; the other categories are reported from that same run,
and the per-category medians are printed beside it.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

CATEGORIES = ("performance", "accessibility", "best-practices", "seo")
METRICS = (
    ("first-contentful-paint", "FCP", "ms"),
    ("largest-contentful-paint", "LCP", "ms"),
    ("total-blocking-time", "TBT", "ms"),
    ("cumulative-layout-shift", "CLS", ""),
    ("speed-index", "SI", "ms"),
)


def score(report: dict, cat: str) -> int:
    value = report["categories"].get(cat, {}).get("score")
    return round(value * 100) if value is not None else -1


def load(report_dir: Path) -> dict[tuple[str, str], list[dict]]:
    runs: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for path in sorted(report_dir.glob("*.json")):
        label, page, _n = path.stem.split("__")
        runs[(label, page)].append(json.loads(path.read_text(encoding="utf-8")))
    return runs


def median_run(reports: list[dict]) -> dict:
    ordered = sorted(reports, key=lambda r: score(r, "performance"))
    return ordered[len(ordered) // 2]


def fmt_metric(report: dict, audit: str, unit: str) -> str:
    value = report["audits"][audit]["numericValue"]
    return f"{value:.3f}" if not unit else f"{value:,.0f}"


def summarise(runs: dict[tuple[str, str], list[dict]]) -> str:
    lines = [
        "| Target | Page | Runs | Perf (median run) | A11y | BP | SEO | Perf, all runs | "
        + " | ".join(m[1] for m in METRICS)
        + " | CPU benchmark |",
        "|---" * (9 + len(METRICS)) + "|",
    ]
    for (label, page), reports in sorted(runs.items()):
        med = median_run(reports)
        perf_all = sorted(score(r, "performance") for r in reports)
        cats = [str(score(med, c)) for c in CATEGORIES]
        metrics = [fmt_metric(med, a, u) for a, _, u in METRICS]
        bench = med.get("environment", {}).get("benchmarkIndex", "")
        lines.append(
            f"| {label} | {page} | {len(reports)} | "
            + " | ".join(cats)
            + f" | {', '.join(map(str, perf_all))} | "
            + " | ".join(metrics)
            + f" | {bench} |"
        )
    lines.append("")
    lines.append("Category medians across runs (each category on its own):")
    lines.append("")
    for (label, page), reports in sorted(runs.items()):
        meds = {c: statistics.median(score(r, c) for r in reports) for c in CATEGORIES}
        lines.append(f"- {label} {page}: " + ", ".join(f"{c} {v:g}" for c, v in meds.items()))
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("report_dir", type=Path)
    parser.add_argument("--summary", type=Path)
    args = parser.parse_args()
    runs = load(args.report_dir)
    if not runs:
        print("no reports found", file=sys.stderr)
        return 1
    text = summarise(runs)
    print(text)
    if args.summary:
        with args.summary.open("a", encoding="utf-8") as fh:
            fh.write("## Lighthouse, mobile\n\n" + text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
