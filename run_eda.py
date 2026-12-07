"""Run complete-case EDA and create a narrative report on the published sales snapshot."""

import math
from decimal import Decimal
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from agent_core.common import LIMIT, ZERO, cli, number, pct, ratio, require, run_staged, table, transactions, write_csv, write_json
from agent_core.plots import GREEN, INK, ORANGE, figure, format_numbers, save
from agent_core.reporting import statistics_explanations

HYPOTHESES = [
    {"id": "H1", "statement": "Giao dịch cận hạn có mức giảm giá cao hơn ngay cả khi đối chiếu trong cùng cửa hàng và nhóm hàng.",
     "test": "Hiệu giảm giá cận hạn trừ bình thường trong từng cửa hàng–nhóm hàng. Gộp hiệu về một giá trị/cửa hàng trước kiểm định dấu."},
    {"id": "H2", "statement": "Cơ cấu nhóm hàng của giao dịch cận hạn khác cơ cấu nhóm hàng của giao dịch bình thường.",
     "test": "Chi-square bảng 2×K của giao dịch COMPLETED. Báo Cramér V và tỷ trọng từng nhóm hàng."},
]


def strength(rho):
    value = abs(rho)
    return "rất yếu" if value < .1 else "yếu" if value < .3 else "vừa" if value < .5 else "mạnh"


def charts(completed, pairs, profile, summary, monthly, category, path):
    values = completed["revenue"].astype(float)
    src = "enriched_transactions.csv · giao dịch COMPLETED · 2025"
    fig, (ax, box) = figure(2, 1, figsize=(9.5, 5.4), height_ratios=[4, 1], sharex=True)
    ax.hist(values, bins=48, color=GREEN, alpha=.9, edgecolor="white")
    ax.axvline(float(summary["mean"]), color=ORANGE, linewidth=2, label="Mean")
    ax.axvline(float(summary["median"]), color=INK, linestyle="--", linewidth=2, label="Median")
    ax.set(title="Phân phối doanh thu mỗi giao dịch hoàn tất", ylabel="Số giao dịch")
    ax.legend()
    box.boxplot(values, orientation="horizontal", showfliers=False, widths=.55)
    box.set(xlabel="Doanh thu mỗi giao dịch (VNĐ)", yticks=[])
    format_numbers(box.xaxis)
    save(fig, path / "01_revenue_distribution.png", src)

    fig, ax = figure(figsize=(9.5, 4.7))
    x = np.arange(len(monthly))
    for col, label, color in (("revenue", "Doanh thu", GREEN), ("gross_profit", "Lợi nhuận gộp", ORANGE)):
        ax.plot(x, monthly[col].astype(float) / 1e6, marker="o", linewidth=2, label=label, color=color)
    for i, label in ((6, "Q3"), (9, "Q4")):
        ax.axvline(i-.5, color=INK, linestyle="--", alpha=.5)
        ax.text(i, .96, label, transform=ax.get_xaxis_transform())
    ax.set(title="Xu hướng doanh thu và lợi nhuận gộp năm 2025", ylabel="Triệu VNĐ",
           xticks=x, xticklabels=[m[-2:] for m in monthly["month"]], xlabel="Tháng")
    ax.grid(axis="y")
    ax.legend()
    save(fig, path / "02_monthly_trend.png", src)

    fig, ax = figure(figsize=(9.5, 4.7))
    x = np.arange(len(category))
    ax.bar(x-.19, category["revenue"].astype(float)/1e6, .36, label="Doanh thu", color=GREEN)
    ax.bar(x+.19, category["gross_profit"].astype(float)/1e6, .36, label="Lợi nhuận gộp", color=ORANGE)
    ax.set(title="Doanh thu và lợi nhuận gộp theo nhóm hàng", ylabel="Triệu VNĐ",
           xticks=x, xticklabels=category["category"], xlabel="Nhóm hàng")
    ax.grid(axis="y")
    ax.legend()
    save(fig, path / "03_group_comparison.png", src)

    fig, ax = figure(figsize=(9.5, 4.9))
    if len(pairs):
        hexes = ax.hexbin(pairs["shelf_days_remaining"], pairs["discount_rate"] * 100,
                          gridsize=38, mincnt=1, bins="log", cmap="viridis", linewidths=0)
        fig.colorbar(hexes, ax=ax, label="Số giao dịch (thang log)")
        points = pairs.groupby("shelf_days_remaining")["discount_rate"].median()
        ax.plot(points.index, points * 100, color=ORANGE, lw=2, label="Median theo ngày")
        ax.legend(loc="upper right")
    ax.set(title="Ngày còn hạn và mức giảm giá",
           xlabel="Số ngày còn hạn lúc bán", ylabel="Giảm giá (%)")
    ax.text(.01, .96, f"Spearman ρ = {number(profile['rho'], 3)} | N = {number(profile['N_valid'])}",
            transform=ax.transAxes, va="top", fontsize=10)
    save(fig, path / "04_shelf_life_vs_discount.png", src)


def build_eda(data, stage):
    sales = transactions(data / "enriched_transactions.csv")
    completed = sales[sales["status"].eq("COMPLETED")].copy()
    require(len(completed) > 1, "Gate 3: không đủ giao dịch COMPLETED cho thống kê mô tả")
    values = completed["revenue"].astype(float)
    desc = {
        "n": len(completed), "mean": ratio(sum(completed["revenue"], ZERO), len(completed)),
        "median": float(values.median()), "std": float(values.std(ddof=1)), "min": int(values.min()),
        "max": int(values.max()), "p25": float(values.quantile(.25)), "p75": float(values.quantile(.75)),
        "ddof": 1, "unit": "VND/transaction", "skewness": float(stats.skew(values, bias=False)),
    }
    cols = ["shelf_days_remaining", "discount_rate"]
    pairs = completed[cols].astype(float).dropna()
    corr_ok = len(pairs) > 2 and pairs.nunique().min() > 1
    rho, p = stats.spearmanr(pairs[cols[0]], pairs[cols[1]]) if corr_ok else (None, None)
    pearson, pearson_p = stats.pearsonr(pairs[cols[0]], pairs[cols[1]]) if corr_ok else (None, None)
    per_day = pairs.groupby(cols[0])[cols[1]].median().diff().dropna()
    p_display = "NA" if p is None else "< 10⁻³⁰⁰" if p == 0 else f"{p:.3g}"
    profile = {
        "method": "Spearman", "rho": rho, "p_value": p, "p_display": p_display, "N_valid": len(pairs),
        "N_excluded": len(completed) - len(pairs), "pearson_r": pearson, "pearson_p": pearson_p,
        "shelf_skew": float(stats.skew(pairs[cols[0]], bias=False)) if corr_ok else None,
        "discount_skew": float(stats.skew(pairs[cols[1]], bias=False)) if corr_ok else None,
        "shelf_kurtosis": float(stats.kurtosis(pairs[cols[0]], bias=False)) if corr_ok else None,
        "discount_kurtosis": float(stats.kurtosis(pairs[cols[1]], bias=False)) if corr_ok else None,
        "day_median_increases": int(per_day.gt(0).sum()), "day_median_decreases": int(per_day.lt(0).sum()),
        "day_median_unchanged": int(per_day.eq(0).sum()),
        "discount_unique": int(pairs[cols[1]].nunique()), "shelf_unique": int(pairs[cols[0]].nunique()),
    }
    require(profile["N_valid"] + profile["N_excluded"] == len(completed), "Gate 3: số cặp EDA không đối soát")
    agg_cols = ["revenue", "gross_profit"]
    monthly = completed.groupby("month")[agg_cols].sum().reindex([f"2025-{m:02}" for m in range(1,13)], fill_value=0).reset_index()
    category = completed.groupby("category", as_index=False)[agg_cols].sum().sort_values("revenue", ascending=False)
    days = pairs.groupby("shelf_days_remaining")["discount_rate"].agg(n="size", median="median", mean="mean").reset_index()
    # Include the largest revenue and quantity among distinct flagged records.
    flagged_rows = completed[completed["is_valid_outlier"].str.lower().eq("true")]
    examples = pd.concat([flagged_rows.nlargest(1, "quantity"), flagged_rows.sort_values("revenue", ascending=False)])
    examples = examples.drop_duplicates("record_id").head(2)
    require(len(examples) >= 2, "Gate 3: thiếu hai ngoại lai hợp lệ để minh họa trên bộ Đề 07")
    top_count = max(1, math.ceil(.01 * len(values)))
    tail = values.nlargest(top_count)
    upper_share = ratio(Decimal(str(tail.sum())), sum(completed["revenue"], ZERO))
    candidate_mean = values.drop(index=tail.index).mean()
    desc.update({"top_one_pct_n": top_count, "top_one_pct_revenue_share": str(upper_share),
                 "sensitivity_mean_without_top_one_pct": float(candidate_mean)})
    frames = {
        "eda_summary_stats": pd.DataFrame([desc]), "eda_correlation": pd.DataFrame([profile]),
        "eda_monthly_trend": monthly, "eda_group_comparison": category, "eda_shelf_day_profile": days,
        "eda_outlier_examples": examples, "eda_hypotheses": pd.DataFrame(HYPOTHESES),
    }
    for key, frame in frames.items():
        write_csv(frame, stage / "data" / f"{key}.csv")
    histogram, edges = np.histogram(values, bins=30)
    write_json({"stats": desc, "correlation": profile,
                "histogram": [{"bin": round(float(edges[i])), "count": int(count)} for i, count in enumerate(histogram)]},
               stage / "data" / "eda_controls.json")
    charts(completed, pairs, profile, desc, monthly, category, stage / "charts")
    display = [(name, number(desc[key], 2)) for name, key in (
        ("n (giao dịch)", "n"), ("Mean", "mean"), ("Median", "median"), ("Std", "std"),
        ("Min", "min"), ("Max", "max"), ("P25", "p25"), ("P75", "p75"),
    )]
    outlier_table = [
        (row.record_id, f"{row.store_id} {row.unit_name}", f"{row.product_id} {row.item_name}",
         row.quantity, number(row.unit_price), pct(row.discount_rate), number(row.revenue),
         row.shelf_days_remaining, row.outlier_reason)
        for row in examples.itertuples(index=False)
    ]
    direction = "thuận" if rho and rho > 0 else "nghịch" if rho and rho < 0 else "không xác định"
    corr_text = f"{direction}, mức {strength(rho)}" if rho is not None else "NA do thiếu biến thiên hoặc cặp hợp lệ"
    report = f"""# Task 3 — Khảo sát giao dịch hoàn tất

## Phân phối doanh thu mỗi giao dịch

{table(("Thống kê", "Giá trị"), display)}

### Ý nghĩa từng chỉ số trên giao dịch COMPLETED

{table(("Chỉ số", "Giá trị", "Diễn giải"), statistics_explanations(desc))}

Đơn vị tiền là VNĐ/giao dịch. Trên {number(desc['n'])} giao dịch, Mean chênh Median {number(float(desc['mean'])-desc['median'], 2)} VNĐ. Skewness {number(desc['skewness'], 3)} đo mức bất đối xứng. Nhóm {number(top_count)} giao dịch lớn nhất đóng góp {pct(upper_share)} doanh thu. Trong phép kiểm tra độ nhạy riêng, Mean của phần còn lại là {number(candidate_mean, 2)} VNĐ. Điều này cho thấy ảnh hưởng của các đơn giá trị cao lên bình quân.

Độ lệch chuẩn mẫu {number(desc['std'], 2)} VNĐ dùng ddof=1 vì dùng các giao dịch quan sát trong năm làm cơ sở đánh giá biến động cho vận hành tương lai. Một nửa giao dịch nằm giữa {number(desc['p25'])} và {number(desc['p75'])} VNĐ. Độ phân tán toàn tập lớn hơn khoảng giá trị thường gặp, nên phân bổ mục tiêu giá trị đơn cần theo dõi riêng các đơn lớn và mức điển hình của từng cửa hàng.

## Hạn còn lại và giảm giá

Có {number(len(pairs))} cặp hợp lệ trong {number(len(completed))} giao dịch COMPLETED. Loại {number(profile['N_excluded'])} dòng thiếu một trong hai biến. Hạn còn lại có {profile['shelf_unique']} mức, giảm giá có {profile['discount_unique']} mức. Skewness lần lượt {number(profile['shelf_skew'], 3)} và {number(profile['discount_skew'], 3)}, excess kurtosis lần lượt {number(profile['shelf_kurtosis'], 3)} và {number(profile['discount_kurtosis'], 3)}. Trung vị theo ngày trong biểu đồ có {profile['day_median_increases']} bước tăng, {profile['day_median_decreases']} bước giảm và {profile['day_median_unchanged']} bước bằng nhau.

Chọn Spearman vì hạn là số nguyên có nhiều đồng hạng, phân phối giảm giá lệch và đường trung vị theo ngày có thể đổi độ dốc. Spearman ρ = {number(rho, 5)}, p {p_display if p == 0 else "= " + p_display}. Liên hệ {corr_text}. Pearson đối chiếu r = {number(pearson, 5)}. Hệ số toàn chuỗi có thể che khác biệt theo nhóm hàng, cửa hàng và khuyến mại. Dữ liệu quan sát chỉ hỗ trợ đánh giá đồng biến/nghịch biến. P-value giao dịch được dùng để mô tả vì giao dịch có thể phụ thuộc trong cùng một cửa hàng.

## Hai giao dịch cần theo dõi

{table(("Mã", "Cửa hàng", "Mặt hàng", "SL", "Đơn giá (VNĐ)", "Giảm giá", "Doanh thu (VNĐ)", "Ngày còn", "Lý do"), outlier_table)}

Các dòng trên có số lượng nguyên dương, giá bán và giá vốn hợp lệ, tỷ lệ giảm giá trong miền và mã nối được danh mục. Nên đối chiếu quy mô đơn lớn với lịch bán của cửa hàng khi dùng số bình quân để lập kế hoạch.

## Biểu đồ

![Phân phối doanh thu](../charts/01_revenue_distribution.png)

![Xu hướng doanh thu và lợi nhuận gộp](../charts/02_monthly_trend.png)

![So sánh nhóm hàng](../charts/03_group_comparison.png)

![Hạn còn lại và giảm giá](../charts/04_shelf_life_vs_discount.png)

## Hai giả thuyết chuyển sang Task 4

{table(("Mã", "Giả thuyết", "Phép kiểm định dự kiến"), [(h['id'], h['statement'], h['test']) for h in HYPOTHESES])}

## Phạm vi

{LIMIT}
"""
    (stage / "reports" / "Task3_EDA_Report.md").write_text(report, encoding="utf-8")
    print(f"Task 3 | COMPLETED={desc['n']} | mean={desc['mean']} | median={desc['median']} | std={desc['std']:.6f}"
          f" | Spearman={number(rho, 8)} | p={p_display} | N_valid={len(pairs)}", flush=True)
    return {"summary": desc, "correlation": profile}


def main():
    args = cli("Task 3 — Khảo sát dữ liệu và biểu đồ").parse_args()
    run_staged(args.output_dir, "task3", lambda stage: build_eda(args.output_dir / "data", stage))


if __name__ == "__main__":
    main()
