"""Grounded chart explanations and immutable, user-selected KPI comparisons."""
import csv
import json
from decimal import Decimal, InvalidOperation
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from agent_core.common import write_json
from agent_core.reporting import optional_decimal, correlation_explanation, render_html

METRICS = {
    "revenue": ("Doanh thu", "VNĐ", "Quy mô doanh thu được ghi nhận.", "Kiểm tra số đơn hoàn tất và giá trị đơn theo cửa hàng."),
    "gross_profit": ("Lợi nhuận gộp", "VNĐ", "Doanh thu còn lại sau giá vốn trực tiếp.", "Phân rã theo nhóm hàng, cửa hàng và kênh; rà soát giá vốn và giảm giá."),
    "gross_margin": ("Biên lợi nhuận gộp", "%", "Lợi nhuận gộp trên mỗi đồng doanh thu.", "Rà soát cơ cấu hàng, mức giảm giá và giá vốn trước khi điều chỉnh giá."),
    "aov": ("Giá trị đơn bình quân", "VNĐ/đơn", "Doanh thu trên một giao dịch hoàn tất.", "Xem thêm số lượng đơn và trung vị; thử gói mua kèm có kiểm soát biên gộp."),
    "target_attainment": ("Hoàn thành chỉ tiêu", "%", "Doanh thu so với targets.csv cùng kỳ; 100% là hoàn thành kế hoạch gốc.", "Theo dõi khoảng thiếu so với kế hoạch ở từng tháng và đơn vị."),
    "near_share": ("Tỷ trọng bán cận hạn", "%", "Tỷ trọng giao dịch hoàn tất còn không quá 3 ngày; chưa đo tồn kho hay hủy hàng.", "Theo dõi thêm biên gộp và cơ cấu nhóm hàng; quản lý xác nhận chiều mục tiêu trước khi hành động."),
}


class Benchmark(BaseModel):
    model_config = ConfigDict(extra="forbid")
    mode: Literal["period", "manual"] = "period"
    current: Literal["2025", "Q3-2025", "Q4-2025"] = "Q4-2025"
    reference: Literal["2025", "Q3-2025", "Q4-2025"] = "Q3-2025"
    values: dict[str, str] = Field(default_factory=dict)
    directions: dict[str, Literal["higher", "lower"]] = Field(default_factory=lambda: {
        key: "lower" if key == "near_share" else "higher" for key in METRICS})

    @model_validator(mode="after")
    def validate_comparison(self):
        if set(self.directions) != set(METRICS):
            raise ValueError("Cần chọn chiều mục tiêu cho đủ 6 KPI.")
        if self.mode == "period":
            if self.current == self.reference or "2025" in (self.current, self.reference):
                raise ValueError("Chọn hai quý khác nhau có cùng độ dài; cả năm dùng mốc tự nhập.")
        else:
            if set(self.values) != set(METRICS):
                raise ValueError("Cần nhập đủ mốc cho 6 KPI.")
            for key, text in self.values.items():
                try:
                    value = Decimal(text)
                except (InvalidOperation, ValueError):
                    raise ValueError(f"Mốc {key} không phải số hợp lệ.")
                if not value.is_finite() or abs(value) > Decimal("1e15"):
                    raise ValueError(f"Mốc {key} vượt phạm vi.")
                if key not in ("gross_profit", "gross_margin") and value < 0:
                    raise ValueError(f"Mốc {key} phải không âm.")
                if key in ("near_share", "gross_margin") and value > 1:
                    raise ValueError(f"Mốc {key} tối đa 100%.")
                if key == "gross_margin" and value < -10:
                    raise ValueError("Biên gộp tối thiểu -1000%.")
        return self


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def fmt(value):
    return "NA" if value is None else f"{Decimal(str(value)):,.2f}".translate(str.maketrans(",.", ".,"))


def comparisons(data, config):
    by_period = {row["period"]: row for row in rows(data / "kpi_summary.csv")}
    actual = by_period[config.current]
    baseline = by_period[config.reference] if config.mode == "period" else config.values
    result = []
    for key, (name, unit, meaning, action) in METRICS.items():
        value, base = optional_decimal(actual[key]), optional_decimal(baseline[key])
        delta = None if value is None or base is None else value - base
        # Relative change is ambiguous with zero/negative bases; keep the absolute difference.
        relative = None if delta is None or base <= 0 else delta / base
        direction = config.directions[key]
        outcome = "NA" if delta is None else "Đạt" if (delta >= 0 if direction == "higher" else delta <= 0) else "Chưa đạt"
        change = "không đủ dữ liệu" if delta is None else "tăng" if delta > 0 else "giảm" if delta < 0 else "không đổi"
        scale = 100 if unit == "%" else 1
        evidence = f"{config.current}: {fmt(None if value is None else value * scale)} {unit}; mốc {fmt(None if base is None else base * scale)} {unit}."
        interpretation = (f"{name} {change}; {outcome.lower()} theo chiều đã chọn "
                          f"({'cao hơn hoặc bằng' if direction == 'higher' else 'thấp hơn hoặc bằng'} mốc). "
                          + ("Đây là mức đạt mốc mục tiêu, không phải tăng trưởng theo thời gian." if config.mode == "manual" else "Đây là so sánh quan sát giữa hai quý, chưa điều chỉnh mùa vụ."))
        result.append({"metric": key, "name": name, "unit": unit, "actual": None if value is None else str(value),
                       "baseline": None if base is None else str(base), "delta": None if delta is None else str(delta),
                       "relative_change": None if relative is None else str(relative), "direction": direction,
                       "outcome": outcome, "evidence": evidence, "meaning": meaning,
                       "interpretation": interpretation, "action": action,
                       "limitation": "Tỷ lệ dùng chênh lệch điểm phần trăm; thay đổi tương đối là NA khi mốc ≤ 0 hoặc thiếu dữ liệu. Chiều mục tiêu do người dùng chọn."})
    return result


def chart_insights(data, stage):
    eda = load(data / "eda_controls.json")
    stats = eda["stats"]
    monthly = rows(data / "eda_monthly_trend.csv")
    categories = rows(data / "eda_group_comparison.csv")
    peak = max(monthly, key=lambda r: Decimal(r["revenue"]))
    top = max(categories, key=lambda r: Decimal(r["revenue"]))
    def insight(evidence, meaning, action, limitation):
        return dict(evidence=evidence, meaning=meaning, action=action, limitation=limitation)
    result = {
        "distribution": insight(f"{stats['n']} giao dịch hoàn tất; mean {fmt(stats['mean'])}, median {fmt(stats['median'])} VNĐ; P25–P75: {fmt(stats['p25'])}–{fmt(stats['p75'])} VNĐ.",
            "So sánh bình quân với trung vị giúp nhận biết ảnh hưởng của đơn lớn và khoảng giá trị thường gặp.",
            "Dùng trung vị và P25–P75 để thiết kế gói mua; rà soát đơn ngoại lai hợp lệ trước khi đặt mục tiêu AOV.", "Các cột là nhóm giá trị; cột ≥800 nghìn gom toàn bộ phần đuôi. Phân phối không dự báo đơn tương lai."),
        "monthly": insight(f"Tháng doanh thu cao nhất: {peak['month']}, doanh thu {fmt(peak['revenue'])} VNĐ, lợi nhuận gộp {fmt(peak['gross_profit'])} VNĐ.",
            "Theo dõi đồng thời doanh thu và lợi nhuận giúp phát hiện tăng bán nhưng hiệu quả giá vốn không tương ứng.",
            "Đối chiếu tháng biến động với giảm giá, giá vốn và cơ cấu hàng trước khi lên kế hoạch bán.", "Một năm dữ liệu chưa đủ kết luận mùa vụ hoặc quan hệ nhân quả."),
        "shelf": insight(f"Spearman ρ = {eda['correlation']['rho']}; {eda['correlation']['N_valid']} cặp hợp lệ.",
            correlation_explanation(eda['correlation']['rho']),
            "Thử chính sách giảm giá theo ngày còn hạn ở nhóm cửa hàng đối chứng, theo dõi cả lợi nhuận gộp.", "Liên hệ quan sát không chứng minh giảm giá gây ra tăng bán; cần kiểm soát nhóm hàng và cửa hàng."),
        "groups": insight(f"Nhóm dẫn đầu doanh thu: {top['category']}, doanh thu {fmt(top['revenue'])} VNĐ, lợi nhuận gộp {fmt(top['gross_profit'])} VNĐ.",
            "Đọc cả doanh thu và lợi nhuận để ưu tiên nhóm hàng có quy mô và hiệu quả phù hợp.",
            "Tính thêm biên gộp, kiểm tra giảm giá và giá vốn trước khi phân bổ nguồn lực.", "Doanh thu lớn chưa đồng nghĩa biên lợi nhuận cao hay nhu cầu tồn kho lớn."),
    }
    if stage == 4:
        for key, filename, dimension in (("categories", "gp_variance_by_category", "category"), ("stores", "gp_variance_by_store_region", "store_id")):
            values = rows(data / f"{filename}.csv")
            driver = max(values, key=lambda r: abs(Decimal(r["Delta_GP"])))
            result[key] = insight(f"{driver[dimension]} có |Δ lợi nhuận gộp| lớn nhất: {fmt(driver['Delta_GP'])} VNĐ (Q4 − Q3).",
                "Xác định nơi đóng góp biến động lớn để ưu tiên điều tra nguyên nhân.",
                "Kiểm tra doanh thu, giá vốn, giảm giá và cơ cấu tại nhóm/cửa hàng này; thử điều chỉnh có nhóm so sánh.",
                "Mỗi chiều phân rã cùng một tổng; không cộng đóng góp nhóm hàng với cửa hàng. Đây là đóng góp kế toán, chưa phải nguyên nhân nhân quả.")
        near = next(row for row in rows(data / "near_expiry_comparison.csv") if row["expiry_group"] == "near")
        result["near"] = insight(f"Nhóm cận hạn có {near['n_completed']} giao dịch hoàn tất; tỷ trọng doanh thu {fmt(Decimal(near['revenue_share']) * 100)}%, biên gộp {fmt(None if optional_decimal(near['gross_margin']) is None else Decimal(near['gross_margin']) * 100)}%.",
            "Đọc đồng thời doanh số, giảm giá và biên gộp để đánh giá đánh đổi khi bán cận hạn.",
            "Theo dõi lợi nhuận gộp khi thử giảm giá theo ngày còn hạn; so sánh cùng nhóm hàng và cửa hàng.",
            "Tỷ trọng doanh thu khác tỷ trọng giao dịch của KPI near_share. Không có dữ liệu tồn kho/hủy hàng để đo mức giảm lãng phí.")
    return result


def build_support(root, config, stage):
    data = root / "data"
    support = {"config": config.model_dump(), "comparisons": comparisons(data, config) if stage >= 3 else [],
               "insights": chart_insights(data, stage), "method": "Tính theo bảng của phiên chạy và quy tắc diễn giải; không dùng API AI."}
    write_json(support, data / "decision_support.json")
    if stage >= 3:
        with (data / "benchmark_comparison.csv").open("w", encoding="utf-8-sig", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=list(support["comparisons"][0]))
            writer.writeheader()
            writer.writerows(support["comparisons"])
    if stage == 4:
        text = "# Mốc KPI và diễn giải biểu đồ\n\nCấu hình được chốt trước khi chạy.\n\n" + json.dumps(config.model_dump(), ensure_ascii=False) + "\n\n"
        for item in support["comparisons"]:
            text += f"## {item['name']}\n\n{item['evidence']} {item['interpretation']}\n\nÝ nghĩa: {item['meaning']}\n\nĐề xuất: {item['action']}\n\nGiới hạn: {item['limitation']}\n\n"
        for key, item in support["insights"].items():
            text += f"## Biểu đồ {key}\n\n" + "\n\n".join(f"{name}: {value}" for name, value in item.items()) + "\n\n"
        text += support["method"]
        (root / "reports" / "DECISION_SUPPORT_REPORT.md").write_text(text, encoding="utf-8")
    return support
