"""Build all six official KPIs from additive monthly-store components."""
from decimal import Decimal

import pandas as pd

from agent_core.common import ZERO, cli, ratio, read_csv, require, run_staged, summarize_transactions, transactions, write_csv

METRICS = {
    "revenue": ("Doanh thu", "Σ r", "VNĐ", "Giao dịch → tháng–đơn vị → chuỗi", "Doanh thu COMPLETED", "—", "Giá trị bán đã ghi nhận"),
    "gross_profit": ("Lợi nhuận gộp", "Σ (r − c)", "VNĐ", "Giao dịch → tháng–đơn vị → chuỗi", "Doanh thu trừ giá vốn trực tiếp", "—", "Phần còn lại sau giá vốn trực tiếp"),
    "gross_margin": ("Biên lợi nhuận gộp", "Σ g / Σ r", "%", "Tháng–đơn vị → chuỗi", "Lợi nhuận gộp", "Doanh thu", "Phần lợi nhuận gộp trên một đồng bán hàng"),
    "aov": ("Giá trị giao dịch hoàn tất bình quân (AOV)", "Σ r / COUNT(COMPLETED)", "VNĐ/giao dịch", "Tháng–đơn vị → chuỗi", "Doanh thu", "Số giao dịch COMPLETED", "Giá trị điển hình theo số bình quân của đơn hoàn tất"),
    "target_attainment": ("Tỷ lệ hoàn thành chỉ tiêu", "Σ r / Σ target", "%", "Tháng–đơn vị → chuỗi", "Doanh thu cùng phạm vi", "Chỉ tiêu doanh thu đã đủ ở các khóa tháng–đơn vị", "Mức thực hiện so với kế hoạch doanh thu"),
    "near_share": ("Tỷ trọng bán cận hạn", "COUNT(COMPLETED và còn ≤3 ngày) / COUNT(COMPLETED)", "%", "Tháng–đơn vị → chuỗi",
                   "Số giao dịch hoàn tất còn ≤3 ngày", "Số giao dịch COMPLETED", "Mức hiện diện của giao dịch cận hạn trong lượng giao dịch hoàn tất"),
}
COUNTS = ("transaction_count", "completed_count", "near_completed_count")
AMOUNTS = ("revenue", "direct_cost", "gross_profit")
SCOPES = {"2025": ("2025-01", "2025-12"), "Q3-2025": ("2025-07", "2025-09"), "Q4-2025": ("2025-10", "2025-12")}


def record_kpis(components, target, *, target_complete=True):
    output = dict(components)
    flags = []
    for field, num, den in (
        ("gross_margin", output["gross_profit"], output["revenue"]),
        ("aov", output["revenue"], output["completed_count"]),
        ("target_attainment", output["revenue"], target if target_complete else None),
        ("near_share", output["near_completed_count"], output["completed_count"]),
    ):
        output[field] = ratio(num, den)
        if output[field] is None:
            flags.append(f"{field}:{'missing_target' if den is None else 'zero_denominator'}")
    output["revenue_target"] = target if target_complete else None
    output["kpi_warnings"] = "|".join(flags)
    return output


def monthly_frame(path):
    frame = read_csv(path)
    for field in COUNTS:
        frame[field] = frame[field].map(int)
    for field in AMOUNTS:
        frame[field] = frame[field].map(Decimal)
    frame["revenue_target"] = frame["revenue_target"].map(lambda value: Decimal(value) if value else None)
    require(not frame.duplicated(["month", "store_id"]).any(), "Gate 3: khóa KPI tháng–đơn vị bị lặp")
    return frame


def sum_components(frame):
    return {**{field: int(frame[field].sum()) for field in COUNTS},
            **{field: sum(frame[field], ZERO) for field in AMOUNTS}}


def build_kpi(data, stage):
    monthly = monthly_frame(data / "monthly_unit_vs_target.csv")
    sales = transactions(data / "enriched_transactions.csv")
    units = [
        {"month": row["month"], "store_id": row["store_id"],
         **record_kpis({key: row[key] for key in (*COUNTS, *AMOUNTS)},
                       row["revenue_target"], target_complete=row["revenue_target"] is not None)}
        for row in monthly.to_dict("records")
    ]
    summary = []
    for scope, (start, end) in SCOPES.items():
        period = monthly[monthly["month"].between(start, end)]
        components = sum_components(period)
        orig = sales[sales["month"].between(start, end)]
        require(components == summarize_transactions(orig), f"Gate 3: KPI khác bảng giao dịch tại {scope}")
        require(components["gross_profit"] == components["revenue"] - components["direct_cost"],
                f"Gate 3: lợi nhuận gộp sai tại {scope}")
        target_complete = not period.empty and period["revenue_target"].notna().all()
        target = sum(period["revenue_target"].dropna(), ZERO) if target_complete else None
        summary.append({"period": scope, **record_kpis(components, target, target_complete=target_complete)})
    write_csv(pd.DataFrame(units), stage / "data" / "kpi_monthly_unit.csv")
    write_csv(pd.DataFrame(summary), stage / "data" / "kpi_summary.csv")
    print("Task 4 KPI | " + " | ".join(f"{r['period']} revenue={r['revenue']} GP={r['gross_profit']}" for r in summary), flush=True)
    return summary


def main():
    args = cli("Task 4 — Tính sáu KPI Đề 07").parse_args()
    run_staged(args.output_dir, "task4-kpi", lambda stage: build_kpi(args.output_dir / "data", stage))


if __name__ == "__main__":
    main()
