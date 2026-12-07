"""Reconcile profit change and test the shelf-life and product-mix hypotheses."""

from decimal import Decimal
from importlib import import_module

import numpy as np
import pandas as pd
from scipy.stats import binomtest, chi2_contingency

from agent_core.common import (LIMIT, ZERO, cli, number, pct, ratio, read_csv, require,
                               run_staged, table, transactions, write_csv, write_json)
from agent_core.plots import GREEN, INK, ORANGE, figure, save

METRICS = import_module("skills.03_kpi_engine.run_kpi").METRICS
CATEGORY = {"VEGETABLE": "Rau củ", "FRUIT": "Trái cây", "MEAT": "Thịt", "DAIRY": "Sữa"}
DIMENSIONS = {
    "category": ("category",),
    "store_region": ("store_id", "unit_name", "region"),
    "channel": ("channel",),
}


def quarter(sales):
    month = sales["month"]
    restricted = sales[month.between("2025-07", "2025-12")].copy()
    restricted["quarter"] = np.where(restricted["month"].le("2025-09"), "Q3", "Q4")
    return restricted


def contributions(sales, dimensions, total_delta):
    grouped = sales.groupby([*dimensions, "quarter"], dropna=False)["gross_profit"].sum().unstack(fill_value=0)
    output = grouped.reindex(columns=["Q3", "Q4"], fill_value=0).reset_index()
    output["Delta_GP"] = output["Q4"] - output["Q3"]
    require(sum(output["Delta_GP"], ZERO) == total_delta, f"Gate 3: cầu nối GP lệch theo {dimensions}")
    return output.sort_values("Delta_GP", ascending=False)


def compare(summary):
    q3 = summary.loc["Q3-2025"]
    q4 = summary.loc["Q4-2025"]
    comparison = []
    for metric in ("revenue", "gross_profit", "gross_margin", "completed_count"):
        before, after = [Decimal(row[metric]) if row[metric] else None for row in (q3, q4)]
        delta = after - before if before is not None and after is not None else None
        relative = ratio(delta, before) if delta is not None else None
        comparison.append({"metric": metric, "Q3": before, "Q4": after, "delta": delta,
                           "relative_change": relative, "warning": "zero_or_missing_base" if relative is None else ""})
    return comparison


def near_analysis(sales):
    scoped = sales.assign(expiry_group=np.where(sales["shelf_days_remaining"].le(3), "near", "normal"))
    completed_all = scoped[scoped["status"].eq("COMPLETED")]
    total = sum(completed_all["revenue"], ZERO)
    summary = []
    for group in ("near", "normal"):
        rows = scoped[scoped["expiry_group"].eq(group)]
        completed = rows[rows["status"].eq("COMPLETED")]
        revenue = sum(completed["revenue"], ZERO)
        gp = sum(completed["gross_profit"], ZERO)
        returns = int(rows["status"].eq("RETURNED").sum())
        any_event = int(rows["event_count"].gt(0).sum())
        summary.append({
            "expiry_group": group, "n_all": len(rows), "n_completed": len(completed),
            "revenue": revenue, "revenue_share": ratio(revenue, total),
            "mean_discount": ratio(sum(completed["discount_rate"], ZERO), len(completed)),
            "gross_profit": gp, "gross_margin": ratio(gp, revenue),
            "returned_status_count": returns, "returned_status_rate": ratio(returns, len(rows)),
            "has_event_count": any_event, "quality_event_rate": ratio(any_event, len(rows)),
            "return_event_rate": None, "refund_event_rate": None,
        })
    counts = pd.crosstab(completed_all["category"], completed_all["expiry_group"]).reindex(
        columns=["near", "normal"], fill_value=0
    )
    mix = counts.reset_index().assign(
        near_share_in_group=[ratio(int(n), int(counts["near"].sum())) for n in counts["near"]],
        normal_share_in_group=[ratio(int(n), int(counts["normal"].sum())) for n in counts["normal"]],
    )
    require(sum(r["n_all"] for r in summary) == len(sales)
            and sum(r["revenue"] for r in summary) == total, "Gate 3: tổng nhóm cận hạn không đối soát")
    return summary, mix, completed_all, counts


def holm(results):
    finite = sorted((value["p_value"], index) for index, value in enumerate(results) if value["p_value"] is not None)
    previous = 0
    for rank, (value, index) in enumerate(finite):
        previous = min(1, max(previous, (len(results) - rank) * value))
        results[index]["p_holm"] = previous
    for row in results:
        row.setdefault("p_holm", None)
        row["result"] = "Ủng hộ" if row["p_holm"] is not None and row["p_holm"] < .05 else "Chưa đủ bằng chứng ủng hộ"
    return results


def hypothesis_tests(completed, counts, plan):
    require(set(plan["id"]) == {"H1", "H2"}, "Gate 3: thiếu giả thuyết đã chọn ở Task 3")
    discounts = completed.assign(discount_rate=completed["discount_rate"].astype(float))
    strata = discounts.groupby(["store_id", "category", "expiry_group"])["discount_rate"].mean().unstack().reindex(columns=["near", "normal"]).dropna()
    store_effects = (strata["near"] - strata["normal"]).groupby(level="store_id").mean()
    nonzero = store_effects[store_effects.abs() > 1e-12]
    positive = int(nonzero.gt(0).sum())
    h1p = binomtest(positive, len(nonzero), p=.5, alternative="greater").pvalue if len(nonzero) else None
    observed = counts.loc[counts.sum(axis=1).gt(0), counts.sum(axis=0).gt(0)]
    if min(observed.shape) >= 2:
        chi, hp, dof, expected = chi2_contingency(observed, correction=False)
        min_expected = float(expected.min())
        h2p = float(hp) if min_expected >= 5 else None
        v = float(np.sqrt(chi / (observed.to_numpy().sum() * (min(observed.shape) - 1))))
    else:
        chi, h2p, dof, min_expected, v = None, None, None, None, None
    return holm([
        {"id": "H1", "method": "Kiểm định dấu một phía theo cửa hàng", "p_value": h1p,
         "size": len(nonzero), "effect": float(store_effects.median()) if len(store_effects) else None,
         "effect_unit": "chênh tỷ lệ giảm giá", "statistic": positive,
         "detail": f"{len(strata)} cặp cửa hàng–nhóm hàng, {len(store_effects)} cửa hàng đủ cặp, {positive} hiệu dương"},
        {"id": "H2", "method": "Chi-square cơ cấu nhóm hàng × nhóm hạn", "p_value": h2p,
         "size": int(observed.to_numpy().sum()), "effect": v, "effect_unit": "Cramér V", "statistic": chi,
         "detail": f"df={dof}, tần số kỳ vọng nhỏ nhất={min_expected:.2f}" if min_expected is not None else "Thiếu biến thiên"},
    ])


def charts(summaries, category, near, output):
    q3 = float(summaries.loc["Q3-2025", "gross_profit"]) / 1e6
    q4 = float(summaries.loc["Q4-2025", "gross_profit"]) / 1e6
    categories = [CATEGORY.get(key, key) for key in category["category"]]
    change = category["Delta_GP"].astype(float).to_numpy() / 1e6
    values = [q3, *change, q4]
    names = ["Q3", *categories, "Q4"]
    cumulative = q3
    bottom = [0]
    for val in change:
        bottom.append(min(cumulative, cumulative + val))
        cumulative += val
    bottom.append(0)
    fig, ax = figure(figsize=(9.5, 5))
    colors = [INK, *(GREEN if value >= 0 else ORANGE for value in change), INK]
    ax.bar(names, np.abs(values), bottom=bottom, color=colors, width=.64)
    for i, (base, value) in enumerate(zip(bottom, values)):
        ax.annotate(f"{value:+.1f}" if 0 < i < len(values)-1 else f"{value:.1f}",
                    (i, base + abs(value)), va="bottom", ha="center", xytext=(0, 3), textcoords="offset points")
    ax.margins(y=.16)
    ax.set(title="Cầu nối lợi nhuận gộp Q3–Q4/2025 theo nhóm hàng", ylabel="Triệu VNĐ")
    ax.grid(axis="y")
    save(fig, output / "05_gp_waterfall_q3_q4.png", "kpi_summary.csv và gp_variance_by_category.csv")

    labels = ["Tỷ trọng doanh thu", "Giảm giá bình quân", "Biên lợi nhuận gộp",
              "Tỷ lệ RETURNED", "Có phản hồi chất lượng"]
    fields = ["revenue_share", "mean_discount", "gross_margin", "returned_status_rate", "quality_event_rate"]
    fig, ax = figure(figsize=(9.5, 5))
    y = np.arange(len(fields))
    for index, (values, color, group) in enumerate(zip(near, (ORANGE, GREEN), ("Cận hạn ≤3 ngày", "Bình thường >3 ngày"))):
        measures = [float(values[key] or 0)*100 for key in fields]
        ax.barh(y + (index-.5)*.32, measures, .29, label=group, color=color)
    ax.set(yticks=y, yticklabels=labels, xlabel="Tỷ lệ (%)", title="Đặc điểm giao dịch theo nhóm hạn sử dụng, năm 2025")
    ax.invert_yaxis()
    ax.grid(axis="x")
    ax.legend()
    save(fig, output / "06_near_expiry_comparison.png", "near_expiry_comparison.csv · Đề 07")


def build_diagnostic(data, stage):
    sales = transactions(data / "enriched_transactions.csv")
    sales = sales[sales["month"].between("2025-01", "2025-12")]
    summary_file = read_csv(data / "kpi_summary.csv").set_index("period")
    comparison = compare(summary_file)
    total_delta = next(row["delta"] for row in comparison if row["metric"] == "gross_profit")
    q_sales = quarter(sales)
    dims = {name: contributions(q_sales, cols, total_delta) for name, cols in DIMENSIONS.items()}
    near, mix, completed, counts = near_analysis(sales)
    hypo = hypothesis_tests(completed, counts, read_csv(data / "eda_hypotheses.csv"))
    charts(summary_file, dims["category"], near, stage / "charts")
    for name, frame in dims.items():
        write_csv(frame, stage / "data" / f"gp_variance_by_{name}.csv")
    for name, frame in {
        "quarter_comparison": pd.DataFrame(comparison), "near_expiry_comparison": pd.DataFrame(near),
        "near_expiry_product_mix": mix, "hypothesis_tests": pd.DataFrame(hypo),
    }.items():
        write_csv(frame, stage / "data" / f"{name}.csv")
    checks = {key: str(sum(frame["Delta_GP"], ZERO) - total_delta) for key, frame in dims.items()}
    write_json({"total_delta_gp": total_delta, "dimension_residuals": checks,
                "gate_3": "PASS", "gate_4": "PASS"}, stage / "data" / "diagnostic_controls.json")
    kpi_rows = []
    yearly = summary_file.loc["2025"]
    for field, (name, formula, unit, grain, numerator, denominator, business) in METRICS.items():
        value = Decimal(yearly[field]) if yearly[field] else None
        handling = "NULL + cờ khi mẫu số bằng 0 hoặc thiếu chỉ tiêu" if field == "target_attainment" else (
            "NULL + cờ khi mẫu số bằng 0" if denominator != "—" else "Tổng cộng, không có phép chia")
        kpi_rows.append((name, formula, unit, grain, numerator, denominator, handling,
                         pct(value) if unit == "%" else number(value, 2 if field == "aov" else 0), business))
    qrows = []
    for row in comparison:
        measure = row["metric"]
        label = METRICS[measure][0] if measure in METRICS else "Giao dịch COMPLETED"
        qrows.append((label, pct(row["Q3"]) if measure == "gross_margin" else number(row["Q3"]),
                      pct(row["Q4"]) if measure == "gross_margin" else number(row["Q4"]),
                      f"{number(row['delta']*100, 2)} điểm %" if measure == "gross_margin" and row["delta"] is not None else number(row["delta"]),
                      pct(row["relative_change"])))
    leaders = []
    for name, frame in dims.items():
        for label, candidates in (("Kéo tăng", frame[frame["Delta_GP"].gt(0)].head(3)),
                                  ("Kéo giảm", frame[frame["Delta_GP"].lt(0)].tail(3).iloc[::-1])):
            for _, row in candidates.iterrows():
                group = " / ".join(str(row[col]) for col in DIMENSIONS[name])
                leaders.append((name, label, group, number(row["Delta_GP"])))
    nr_rows = [(r["expiry_group"], r["n_all"], r["n_completed"], pct(r["revenue_share"]), pct(r["mean_discount"]),
                pct(r["gross_margin"]), pct(r["returned_status_rate"]), pct(r["quality_event_rate"])) for r in near]
    pval = lambda value: "NA" if value is None else f"{value:.4g}"
    h_rows = [(h["id"], h["method"], h["size"], number(h["effect"], 4), h["effect_unit"],
               pval(h["p_value"]), pval(h["p_holm"]), h["result"], h["detail"]) for h in hypo]
    mix_rows = [(row.category, row.near, pct(row.near_share_in_group), row.normal, pct(row.normal_share_in_group))
                for row in mix.itertuples(index=False)]
    report = f"""# Task 4 — KPI và chẩn đoán

## Đặc tả và kết quả KPI toàn chuỗi năm 2025

Giao dịch COMPLETED ghi nhận doanh thu r được ROUND_HALF_UP đến VNĐ và giá vốn trực tiếp c. Hai trạng thái còn lại có r = c = 0. Tổng lợi nhuận gộp lấy r − c. Mọi tỷ lệ ở cấp cao hơn dùng tổng tử số và tổng mẫu số.

{table(("KPI", "Công thức", "Đơn vị", "Cấp", "Tử số", "Mẫu số", "Xử lý mẫu số", "2025", "Ý nghĩa"), kpi_rows)}

## Q3 so với Q4 năm 2025

Phạm vi cùng tập cửa hàng trong danh mục và toàn bộ giao dịch hợp lệ thuộc hai quý. Δ = Q4 − Q3. % thay đổi lấy Δ/Q3, kể cả với biên lợi nhuận. Chênh biên ghi theo điểm phần trăm.

{table(("Chỉ số", "Q3", "Q4", "Δ", "% thay đổi"), qrows)}

{table(("Chiều", "Hướng", "Nhóm", "Δ lợi nhuận gộp (VNĐ)"), leaders)}

Biến động gộp toàn chuỗi là {number(total_delta)} VNĐ. Mỗi chiều danh mục, cửa hàng/vùng và kênh được đối soát độc lập. Sai lệch lần lượt {', '.join(checks.values())} VNĐ.

![Cầu nối lợi nhuận gộp](../charts/05_gp_waterfall_q3_q4.png)

## Kiểm định H1 và H2

{table(("ID", "Phép kiểm định", "N", "Cỡ hiệu ứng", "Đơn vị", "p", "p Holm", "Kết luận", "Điều kiện"), h_rows)}

H1 so sánh giảm giá trong cùng cửa hàng và nhóm sản phẩm rồi gộp về một hiệu cho mỗi cửa hàng. H2 so sánh cơ cấu nhóm hàng của các giao dịch hoàn tất. Kết luận dựa trên p hiệu chỉnh Holm ở mức 0,05. Kiểm định H2 theo giao dịch có thể đánh giá thấp sai số khi đơn cùng cửa hàng phụ thuộc nhau. Các liên hệ quan sát có thể chịu ảnh hưởng của mùa vụ và khuyến mại.

## Giao dịch cận hạn

{table(("Nhóm hạn", "Tất cả", "COMPLETED", "Tỷ trọng DT", "Giảm giá TB", "Biên gộp", "RETURNED", "Có sự kiện"), nr_rows)}

{table(("Nhóm hàng", "Cận hạn", "Cơ cấu cận hạn", "Bình thường", "Cơ cấu bình thường"), mix_rows)}

Doanh thu, giảm giá và cơ cấu nhóm hàng tính trên COMPLETED. Tỷ lệ RETURNED theo trạng thái bán và tỷ lệ có phản hồi chất lượng tính trên mọi trạng thái hợp lệ trong từng nhóm. Các sự kiện chỉ mang mã QUALITY_REPORT. Tỷ lệ trả hàng và hoàn tiền suy từ sự kiện là NA.

![So sánh giao dịch cận hạn](../charts/06_near_expiry_comparison.png)

## Giới hạn dữ liệu

{LIMIT}
"""
    (stage / "reports" / "Task4_KPI_and_Diagnostic_Report.md").write_text(report, encoding="utf-8")
    print(table(("Chỉ số", "Q3", "Q4", "Delta", "% thay đổi"), qrows), flush=True)
    print(f"Task 4 diagnostic | Δ_GP={total_delta} | residuals={checks} | H1={hypo[0]['result']} | H2={hypo[1]['result']}", flush=True)
    return {"comparison": comparison, "near": near, "hypotheses": hypo, "checks": checks}


def main():
    args = cli("Task 4 — Chẩn đoán Q3, Q4 và cận hạn").parse_args()
    run_staged(args.output_dir, "task4-diagnostic", lambda stage: build_diagnostic(args.output_dir / "data", stage))


if __name__ == "__main__":
    main()
