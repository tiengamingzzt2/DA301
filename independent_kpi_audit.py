"""Independent stdlib audit from transaction inputs and the original target file."""
import argparse
import csv
import json
from decimal import Decimal, ROUND_HALF_UP, localcontext
from pathlib import Path


def records(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        yield from csv.DictReader(handle)


def check(data, source):
    spans = {"2025": ("2025-01", "2025-12"), "Q3-2025": ("2025-07", "2025-09"),
             "Q4-2025": ("2025-10", "2025-12")}
    totals = {key: dict(r=Decimal(0), g=Decimal(0), n=0, near=0, targ=Decimal(0)) for key in spans}
    rounding_examples, bankers_bias = [], Decimal(0)
    for row in records(data / "clean.csv"):
        if row["status"] != "COMPLETED":
            continue
        qty, price, cost, discount = (Decimal(row[key]) for key in ("quantity", "unit_price", "unit_cost", "discount_rate"))
        raw = qty * price * (1 - discount)
        r = raw.quantize(Decimal("1"), rounding=ROUND_HALF_UP)
        old = Decimal(round(float(qty) * float(price) * (1 - float(discount))))
        if old != r:
            bankers_bias += r - old
            rounding_examples.append({"record_id": row["record_id"], "before": str(old),
                                      "after": str(r), "unrounded": str(raw)})
        for scope, (start, end) in spans.items():
            if start <= row["record_date"][:7] <= end:
                values = totals[scope]
                values["r"] += r
                values["g"] += r - qty * cost
                values["n"] += 1
                values["near"] += int(int(row["shelf_days_remaining"]) <= 3)
    for row in records(source / "targets.csv"):
        for scope, (start, end) in spans.items():
            if start <= row["month"] <= end:
                totals[scope]["targ"] += Decimal(row["revenue_target"].replace(",", ""))

    def divide(num, den):
        if den == 0:
            return None
        with localcontext() as ctx:
            ctx.prec = 45
            return (Decimal(num) / Decimal(den)).quantize(Decimal("1e-12"), rounding=ROUND_HALF_UP)

    comparisons = []
    for row in records(data / "kpi_summary.csv"):
        sums = totals[row["period"]]
        expected = {"revenue": sums["r"], "gross_profit": sums["g"],
                    "gross_margin": divide(sums["g"], sums["r"]),
                    "aov": divide(sums["r"], sums["n"]),
                    "target_attainment": divide(sums["r"], sums["targ"]),
                    "near_share": divide(sums["near"], sums["n"])}
        for metric, value in expected.items():
            displayed = Decimal(row[metric]) if row[metric] else None
            equal = displayed == value
            comparisons.append({"period": row["period"], "metric": metric,
                                "expected": str(value), "actual": str(displayed), "pass": equal,
                                "diff": str(displayed - value) if value is not None and displayed is not None else None})
    if len(comparisons) != 18 or not all(row["pass"] for row in comparisons):
        raise ValueError(f"Gate 3: đối soát độc lập không đạt {comparisons}")
    return {"checks": comparisons, "rounding_edge_case": {"affected_rows": len(rounding_examples),
            "corrected_revenue_difference": str(bankers_bias), "examples": rounding_examples[:8]}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--evidence", type=Path, required=True)
    args = parser.parse_args()
    result = check(args.data, args.source)
    args.evidence.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Gate 3 | {len(result['checks'])}/18 exact | edge cases={result['rounding_edge_case']['affected_rows']}")


if __name__ == "__main__":
    main()
