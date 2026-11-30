#!/usr/bin/env python3
"""Frozen-output verification for CISC7204 Class G Team 04.

Run from the package root:
    python verification/verify_outputs.py --package .

The script checks the coverage manifest, the four reviewed result tables,
the six figures and the headline key values. It does not re-run the analysis;
it verifies that the evidence shipped with the report is intact and internally
consistent. The full raw-data pipeline is described in README.md.
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    Image = None

EXPECTED = {
    "months": (93.0, 0.0),
    "cumulative_arrivals_m": (194.10, 0.01),
    "mean_occupancy_pct": (68.6, 0.1),
    "pearson_all": (0.960, 0.001),
    "spearman_all": (0.942, 0.001),
    "mainland_recovery_share_pct": (71.2, 0.1),
    "hong_kong_recovery_share_pct": (20.0, 0.1),
    "taiwan_recovery_share_pct": (2.4, 0.1),
    "mean_arrivals_2019_m": (3.28, 0.01),
    "mean_arrivals_disruption_m": (0.54, 0.01),
    "mean_arrivals_recovery_m": (3.01, 0.01),
    "mean_occupancy_2019_pct": (90.8, 0.1),
    "mean_occupancy_disruption_pct": (38.7, 0.1),
    "mean_occupancy_recovery_pct": (86.6, 0.1),
    "aug_2026_recovery_index": (124.0, 0.1),
}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def check_panel(package: Path) -> tuple[bool, str]:
    path = package / "data" / "processed" / "panel_months.csv"
    if not path.exists():
        return False, f"missing {path}"
    rows = read_csv(path)
    months = [r["month"] for r in rows]
    ok = (
        len(rows) == 93
        and len(set(months)) == 93
        and min(months) == "2019-01"
        and max(months) == "2026-09"
    )
    return ok, f"{len(rows)} rows, {len(set(months))} unique months, {min(months)}..{max(months)}"


def check_table(package: Path, name: str, expected_rows: int, expected_cols: int) -> tuple[bool, str]:
    path = package / "outputs" / "tables" / name
    if not path.exists():
        return False, f"missing {path}"
    rows = read_csv(path)
    cols = len(rows[0]) if rows else 0
    ok = len(rows) == expected_rows and cols == expected_cols
    return ok, f"{len(rows)} rows, {cols} columns"


def check_figure(package: Path, name: str) -> tuple[bool, str]:
    path = package / "figures" / name
    if not path.exists():
        return False, f"missing {path}"
    if Image is None:
        return True, "present (Pillow not installed; width not checked)"
    with Image.open(path) as im:
        ok = im.width >= 2400
        return ok, f"{im.width}x{im.height}px"


def check_keys(package: Path) -> tuple[bool, str]:
    path = package / "verification" / "key_results.csv"
    if not path.exists():
        return False, f"missing {path}"
    rows = {r["key"]: r for r in read_csv(path)}
    failures = []
    for key, (expected, tol) in EXPECTED.items():
        if key not in rows:
            failures.append(f"{key} missing")
            continue
        try:
            observed = float(rows[key]["value"])
        except ValueError:
            failures.append(f"{key} not numeric")
            continue
        if abs(observed - expected) > tol:
            failures.append(f"{key}: {observed} (expected {expected} +/- {tol})")
    if failures:
        return False, "; ".join(failures)
    return True, f"{len(EXPECTED)} key values within tolerance"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", default=".", help="path to the package root")
    args = parser.parse_args()
    package = Path(args.package).resolve()

    checks = []
    checks.append(("panel coverage", check_panel(package)))
    checks.append(("T1 period summary", check_table(package, "T1_period_summary.csv", 4, 6)))
    checks.append(("T2 source-market shares", check_table(package, "T2_source_market_shares.csv", 5, 4)))
    checks.append(("T3 correlations", check_table(package, "T3_correlations.csv", 4, 4)))
    checks.append(("T4 recovery index", check_table(package, "T4_recovery_index.csv", 8, 13)))
    for name in ["F1.png", "F2.png", "F3.png", "F4.png", "F5.png", "F6.png"]:
        checks.append((f"figure {name[:2]}", check_figure(package, name)))
    checks.append(("key values", check_keys(package)))

    passed = 0
    for i, (label, (ok, detail)) in enumerate(checks, 1):
        status = "PASS" if ok else "FAIL"
        print(f"[{i:02d}/{len(checks):02d}] {label:<28} {status}  {detail}")
        if ok:
            passed += 1

    print(f"\nRESULT: {passed}/{len(checks)} checks passed")
    if passed != len(checks):
        print("Fix the failed output or explain the difference; do not edit the expected values to make a check pass.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
