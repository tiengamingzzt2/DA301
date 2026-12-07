"""Build the executive handoff from the current run's computed tables."""
import base64
import json
import re
from decimal import Decimal

import markdown
import pandas as pd

from agent_core.common import LIMIT, ZERO, number, pct, ratio, read_csv, table, transactions, write_csv

TEAM = (
    ("Nguyễn Bắc Việt Tiến", "Dữ liệu", "Chuẩn hóa, cách ly, khử lặp, nối bảng và đối soát nguồn; kiểm tra dữ liệu đầu vào khi Agent dừng."),
    ("Cung Gia Khánh", "EDA", "Thống kê, biểu đồ, ngoại lai và giả thuyết; rà soát ý nghĩa và giới hạn của các kết luận."),
    ("Đỗ Duy Trường", "KPI, chẩn đoán và tích hợp", "Sáu KPI, kiểm toán, phân rã lợi nhuận, kiểm thử, Web và đóng gói; tổng hợp báo cáo để nhóm cùng duyệt."),
)


def optional_decimal(value):
    return None if value is None or str(value).strip() in ("", "NA") else Decimal(str(value))


def correlation_explanation(rho):
    if rho is None or pd.isna(rho):
        return "Không có hệ số hợp lệ để diễn giải chiều liên hệ; cần kiểm tra số cặp và độ biến thiên."
    if rho < 0:
        return "Hệ số âm thể hiện liên hệ nghịch giữa số ngày còn hạn và mức giảm giá."
    if rho > 0:
        return "Hệ số dương thể hiện liên hệ thuận giữa số ngày còn hạn và mức giảm giá."
    return "Hệ số bằng 0 cho thấy chưa có liên hệ đơn điệu trong các cặp được xét."


def statistics_explanations(stats):
    """Explain every requested statistic for the COMPLETED population."""
    return [
        ("Số quan sát", number(stats["n"]), "Số giao dịch COMPLETED được dùng để tính các thống kê bên dưới."),
        ("Mean", number(Decimal(str(stats["mean"])), 2), "Doanh thu bình quân một giao dịch hoàn tất, VNĐ/giao dịch; các đơn lớn có thể kéo mức này lên."),
        ("Median", number(stats["median"], 2), "Mốc giữa của doanh thu: ít nhất 50% giao dịch không vượt mốc này và ít nhất 50% không thấp hơn mốc này."),
        ("Độ lệch chuẩn mẫu", number(stats["std"], 2), "Đo mức phân tán quanh Mean bằng VNĐ, dùng ddof=1. Giá trị lớn cho thấy bình quân chưa mô tả đủ độ biến động; đây không phải khoảng doanh thu bảo đảm."),
        ("Min", number(stats["min"]), "Doanh thu nhỏ nhất quan sát được trong giao dịch hoàn tất, VNĐ/giao dịch; không phải ngưỡng giá bán đề xuất."),
        ("Max", number(stats["max"]), "Doanh thu lớn nhất quan sát được, VNĐ/giao dịch; kiểm tra dấu vết và tính hợp lệ trước khi dùng để lập kế hoạch."),
        ("P25", number(stats["p25"]), "Phân vị 25% của doanh thu, VNĐ/giao dịch: khoảng một phần tư giao dịch nằm ở hoặc dưới mốc này."),
        ("P75", number(stats["p75"]), "Phân vị 75% của doanh thu, VNĐ/giao dịch: khoảng ba phần tư giao dịch nằm ở hoặc dưới mốc này. Khoảng P25–P75 mô tả nửa giữa của phân phối."),
    ]


def action_baselines(sales):
    rows = []
    for store in ("U008", "U017", "U023"):
        for category in ("MEAT", "VEGETABLE"):
            selected = sales[sales["store_id"].eq(store) & sales["category"].eq(category)]
            q3 = sum(selected.loc[selected["month"].between("2025-07", "2025-09"), "gross_profit"], ZERO)
            q4 = sum(selected.loc[selected["month"].between("2025-10", "2025-12"), "gross_profit"], ZERO)
            near = selected[selected["status"].eq("COMPLETED") & selected["shelf_days_remaining"].le(3)]
            revenue, gp = sum(near["revenue"], ZERO), sum(near["gross_profit"], ZERO)
            rows.append({"store_id": store, "category": category, "gp_q3": q3, "gp_q4": q4,
                         "near_completed": len(near), "near_revenue": revenue, "near_gross_profit": gp,
                         "delta_gp": q4-q3, "near_gross_margin": ratio(gp, revenue)})
    return pd.DataFrame(rows)


def render_html(report, charts):
    body = markdown.markdown(report, extensions=["tables", "fenced_code"])
    def embed(match):
        name = match.group(1)
        image = charts / name
        encoded = base64.b64encode(image.read_bytes()).decode("ascii")
        return f'src="data:image/png;base64,{encoded}"'
    body = re.sub(r'src="\.\./charts/([^"/]+\.png)"', embed, body)
    return """<!doctype html><html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Báo cáo điều hành Tươi Mỗi Ngày, DA301 Đề 07</title>
<style>body{margin:0;background:#f5f7fa;color:#183047;font:16px/1.6 Arial,sans-serif}
header,main{max-width:1080px;margin:20px auto;padding:24px;background:white}
header{display:flex;justify-content:space-between;align-items:center}h1,h2,h3{line-height:1.25}
h2{margin-top:2em;border-bottom:1px solid #cbd5e1;padding-bottom:10px}table{border-collapse:collapse;width:100%;font-size:14px}
th,td{border:1px solid #d9e2ec;padding:9px;text-align:left;vertical-align:top}th{background:#edf4f8}
img{max-width:100%;height:auto}a{color:#145a80}button{padding:8px 14px}code{overflow-wrap:anywhere}
@media(max-width:700px){main,header{margin:8px;padding:14px}table{display:block;overflow-x:auto}}
@media print{body{background:white}main,header{max-width:none;margin:0}button{display:none}tr,img{break-inside:avoid}h2,h3{break-after:avoid}}
</style></head><body><header><strong>Tươi Mỗi Ngày, DA301 Đề 07</strong>
<button type="button" onclick="window.print()">In hoặc lưu PDF</button></header><main>""" + body + "</main></body></html>"


def build_executive(data, stage):
    sales = transactions(data / "enriched_transactions.csv")
    kpis = read_csv(data / "kpi_summary.csv").set_index("period")
    year, q3, q4 = (kpis.loc[p] for p in ("2025", "Q3-2025", "Q4-2025"))
    eda = json.loads((data / "eda_controls.json").read_text(encoding="utf-8"))
    stats, corr = eda["stats"], eda["correlation"]
    quality = json.loads((data / "task2_controls.json").read_text(encoding="utf-8"))
    near = read_csv(data / "near_expiry_comparison.csv").set_index("expiry_group")
    hypotheses = read_csv(data / "hypothesis_tests.csv")
    categories = read_csv(data / "gp_variance_by_category.csv")
    categories["Delta_GP"] = categories["Delta_GP"].map(Decimal)
    stores = read_csv(data / "gp_variance_by_store_region.csv")
    stores["Delta_GP"] = stores["Delta_GP"].map(Decimal)
    delta = Decimal(q4["gross_profit"]) - Decimal(q3["gross_profit"])
    category_labels = {"VEGETABLE": "Rau củ", "MEAT": "Thịt", "DAIRY": "Sữa", "FRUIT": "Trái cây"}
    largest = categories.loc[categories["Delta_GP"].map(abs).idxmax()]
    leaders = stores.assign(magnitude=stores["Delta_GP"].map(abs)).sort_values("magnitude", ascending=False).head(3)
    baseline = action_baselines(sales)
    write_csv(baseline, stage / "data" / "action_baselines.csv")
    b17 = baseline[baseline["store_id"].eq("U017") & baseline["category"].eq("VEGETABLE")].iloc[0]
    b23 = baseline[baseline["store_id"].eq("U023") & baseline["category"].eq("VEGETABLE")].iloc[0]
    b08 = baseline[baseline["store_id"].eq("U008") & baseline["category"].eq("MEAT")].iloc[0]
    kpi_labels = [("Doanh thu", "revenue", "VNĐ"), ("Lợi nhuận gộp", "gross_profit", "VNĐ"),
                  ("Biên lợi nhuận gộp", "gross_margin", "%"), ("Giá trị giao dịch hoàn tất bình quân", "aov", "VNĐ/giao dịch"),
                  ("Tỷ lệ hoàn thành chỉ tiêu", "target_attainment", "%"), ("Tỷ trọng bán cận hạn", "near_share", "%")]
    kpi_table = [(label, pct(optional_decimal(year[key])) if unit == "%" else number(optional_decimal(year[key]), 2 if key == "aov" else 0), unit)
                 for label, key, unit in kpi_labels]
    quarters = []
    for label, key in (("Doanh thu", "revenue"), ("Lợi nhuận gộp", "gross_profit"), ("Biên gộp", "gross_margin")):
        before, after = optional_decimal(q3[key]), optional_decimal(q4[key])
        difference = after-before if before is not None and after is not None else None
        quarters.append((label, pct(before) if key == "gross_margin" else number(before),
                         pct(after) if key == "gross_margin" else number(after),
                         f"{number(difference*100, 2)} điểm %" if key == "gross_margin" and difference is not None else number(difference)))
    expiry = [(label, pct(optional_decimal(near.loc["near", key])), pct(optional_decimal(near.loc["normal", key]))) for label, key in (
        ("Tỷ trọng doanh thu", "revenue_share"), ("Giảm giá bình quân", "mean_discount"), ("Biên gộp", "gross_margin"),
        ("Tỷ lệ trạng thái RETURNED", "returned_status_rate"), ("Tỷ lệ có phản hồi chất lượng", "quality_event_rate"))]
    mean = optional_decimal(stats['mean'])
    mean_gap = mean - Decimal(str(stats['median'])) if mean is not None else None
    mean_description = (f"Mean {'cao hơn' if mean_gap > 0 else 'thấp hơn'} Median **{number(abs(mean_gap), 2)} VNĐ/giao dịch**"
                        if mean_gap else "Mean bằng Median trong tập quan sát" if mean_gap == 0 else "Mean không xác định do thiếu mẫu số hợp lệ")
    spread_description = (f"Độ lệch chuẩn bằng {pct(ratio(Decimal(str(stats['std'])), mean))} Mean, thể hiện mức phân tán của doanh thu quanh bình quân."
                          if mean else "Mean bằng 0 hoặc không xác định nên không diễn giải tỷ lệ độ lệch chuẩn trên Mean.")
    report = f"""# Hiệu quả bán hàng và rủi ro hạn sử dụng

**Tươi Mỗi Ngày, DA301 Đề 07. Báo cáo điều hành từ kết quả của lần chạy này.**

Dữ liệu giả lập năm 2025, cùng phạm vi 30 cửa hàng khi so sánh Q3 (07–09) và Q4 (10–12). Tiền tính bằng VNĐ. Replay tháng 01/2026 chỉ dùng kiểm thử trên bản sao trạng thái.

## Cách sử dụng sản phẩm

Chọn bộ chuẩn Đề 07 hoặc CSV thay nguồn A/B, bấm **Chạy Agent (4 Skills)**, theo dõi các Gate và xem **Chất lượng dữ liệu**, **EDA & biểu đồ**, **KPI & chẩn đoán**. Mục **Kiểm thử trực tiếp** thử replay và thiếu cột. Mục **Tải kết quả** cung cấp các bảng, báo cáo và ZIP của phiên chạy.

Kết quả hiện tại được giữ trong phiên trình duyệt. Tải ZIP trước khi tải lại trang. Báo cáo HTML này mở độc lập, có hình nhúng và nút in; các liên kết tới CSV hoạt động khi giải nén cả gói và giữ cấu trúc thư mục.

## Sáu KPI toàn chuỗi năm 2025

{table(("KPI", "Giá trị", "Đơn vị"), kpi_table)}

Doanh thu ghi nhận trên COMPLETED sau giảm giá và làm tròn từng giao dịch theo ROUND_HALF_UP. Giá vốn ghi nhận bằng lượng nhân giá vốn đơn vị. CANCELLED và RETURNED có doanh thu và giá vốn ghi nhận bằng 0 theo đề. Biên gộp là tỷ lệ của tổng; AOV chia cho {number(int(year['completed_count']))} giao dịch hoàn tất; hoàn thành chỉ tiêu chia cho {number(optional_decimal(year['revenue_target']))} VNĐ chỉ tiêu cùng phạm vi. Mẫu số 0 hoặc thiếu chỉ tiêu trả NA kèm lý do.

## Ba phát hiện có bằng chứng

### 1. Biến động lợi nhuận gộp tập trung ở một số nhóm hàng và cửa hàng

{table(("Chỉ số", "Q3/2025", "Q4/2025", "Chênh lệch Q4 − Q3"), quarters)}

Lợi nhuận gộp thay đổi **{number(delta)} VNĐ**, tương ứng **{pct(ratio(delta, Decimal(q3['gross_profit'])))}**. Nhóm có độ lớn đóng góp cao nhất là **{category_labels.get(largest['category'], largest['category'])}**, chênh **{number(largest['Delta_GP'])} VNĐ**. Đây là phân rã đóng góp kế toán, chưa xác định nguyên nhân.

{table(("Cửa hàng", "Vùng", "Chênh lợi nhuận gộp (VNĐ)"), [(r.store_id, r.region, number(r.Delta_GP)) for r in leaders.itertuples()])}

Từng chiều nhóm hàng, cửa hàng/vùng và kênh được đối soát độc lập; không cộng các chiều thành một tổng.
[Bảng nhóm hàng](../data/gp_variance_by_category.csv), [bảng cửa hàng](../data/gp_variance_by_store_region.csv), [bảng kênh](../data/gp_variance_by_channel.csv).

![Cầu nối lợi nhuận gộp](../charts/05_gp_waterfall_q3_q4.png)

### 2. Phân phối doanh thu và ảnh hưởng của giao dịch lớn

{table(("Chỉ số", "Giá trị", "Ý nghĩa trong bộ dữ liệu"), statistics_explanations(stats))}

{mean_description}. Nhóm {number(stats['top_one_pct_n'])} giao dịch lớn nhất đóng góp {pct(optional_decimal(stats['top_one_pct_revenue_share']))} doanh thu. {spread_description} Ngoại lai hợp lệ vẫn được giữ trong kết quả chính; phép thử loại tạm nhóm trên chỉ nhằm đánh giá độ nhạy.
[Bảng thống kê](../data/eda_summary_stats.csv), [hai ngoại lai minh họa](../data/eda_outlier_examples.csv).

![Phân phối doanh thu](../charts/01_revenue_distribution.png)

### 3. Đặc điểm giao dịch cận hạn và mức giảm giá

Spearman ρ = **{number(corr['rho'], 5)}**, trên **{number(corr['N_valid'])} cặp COMPLETED hợp lệ**. {correlation_explanation(corr['rho'])} Tương quan quan sát chịu ảnh hưởng của cơ cấu hàng, mùa vụ và khuyến mại; không chứng minh tác động nhân quả của giảm giá.

{table(("Chỉ số", "Cận hạn ≤3 ngày", "Bình thường >3 ngày"), expiry)}

Giảm giá, doanh thu và biên gộp dùng COMPLETED. Tỷ lệ RETURNED và tỷ lệ có QUALITY_REPORT dùng mọi giao dịch hợp lệ của từng nhóm. QUALITY_REPORT là phản hồi, cần đọc nội dung trước khi kết luận có vấn đề chất lượng.

{table(("Giả thuyết", "p Holm", "Kết luận"), [(r.id, f'{float(r.p_holm):.4g}' if r.p_holm else 'NA', r.result) for r in hypotheses.itertuples()])}

[So sánh hai nhóm hạn](../data/near_expiry_comparison.csv), [cơ cấu nhóm hàng](../data/near_expiry_product_mix.csv), [kiểm định](../data/hypothesis_tests.csv).
![So sánh hai nhóm hạn](../charts/06_near_expiry_comparison.png)

## Hai hành động đề xuất để quản lý xem xét

Đây là kế hoạch thử nghiệm, chưa phải tác động đã được chứng minh. Thời gian và ngưỡng quyết định dưới đây là đề xuất cần người quản lý phê duyệt trước khi thực hiện.

### 1. Thử ngưỡng giảm giá rau củ cận hạn tại U017 và U023

| Nội dung | Kế hoạch |
|---|---|
| Căn cứ | U017 có biên gộp rau củ cận hạn {pct(b17['near_gross_margin'])} trên {number(int(b17['near_completed']))} giao dịch hoàn tất; lãi gộp rau củ U023 thay đổi {number(b23['delta_gp'])} VNĐ giữa hai quý. |
| Phụ trách | Quản lý kinh doanh phê duyệt chính sách. Đỗ Duy Trường lập bảng theo dõi, Cung Gia Khánh đánh giá nhóm so sánh, Nguyễn Bắc Việt Tiến kiểm tra đầu vào. |
| Thực hiện | Tuần 1 chọn SKU, khung giờ và nhóm so sánh tương đương, chốt biên gộp tối thiểu theo giá vốn thực tế. Tuần 2–5 thử chính sách và rà soát hàng tuần; giữ nguyên quy định an toàn thực phẩm. |
| KPI và mẫu số | Lãi gộp/giao dịch = tổng lãi gộp chia số COMPLETED; biên gộp = tổng lãi gộp chia doanh thu. Theo dõi số COMPLETED, giảm giá và RETURNED chia mọi giao dịch hợp lệ của từng nhóm thử/so sánh. |
| Tiêu chí đề xuất | Chỉ xem xét mở rộng khi lãi gộp/giao dịch cao hơn nhóm so sánh, số COMPLETED không giảm quá 5%, tỷ lệ RETURNED không tăng quá 0,5 điểm %. Nếu không đạt hoặc có phản ánh chất lượng cần xác minh, tạm dừng để quản lý rà soát. |
| Giới hạn | Cần kiểm soát giá vốn, khuyến mại và mùa vụ; đủ số quan sát trước khi kết luận. Không suy ra hiệu quả hàng hủy hoặc tồn kho từ dữ liệu bán. |

### 2. Rà soát thịt tại U008 và rau củ tại U023

| Nội dung | Kế hoạch |
|---|---|
| Căn cứ | Lãi gộp thịt U008 thay đổi {number(b08['delta_gp'])} VNĐ; rau củ U023 thay đổi {number(b23['delta_gp'])} VNĐ giữa hai quý. Biến động là dấu hiệu để kiểm tra, chưa phải bằng chứng chất lượng kém. |
| Phụ trách | Nguyễn Bắc Việt Tiến đối chiếu dấu vết, Cung Gia Khánh tổng hợp phản hồi và cơ cấu, Đỗ Duy Trường theo dõi KPI; quản lý cửa hàng xác minh lô và quyết định khắc phục. |
| Thực hiện | Trong 5 ngày làm việc, rà soát SKU, giá vốn, giảm giá, RETURNED và nội dung QUALITY_REPORT; kiểm tra hồ sơ lô và bảo quản tại cửa hàng. Theo dõi lại 2 tuần sau khắc phục. |
| KPI và mẫu số | Lãi gộp và biên gộp theo SKU/cửa hàng; RETURNED và tỷ lệ có QUALITY_REPORT chia mọi giao dịch hợp lệ của cùng nhóm và kỳ. |
| Tiêu chí đề xuất | Mọi trường hợp được chọn phải có dấu vết và kết luận xác minh trong 5 ngày. Chỉ đóng rà soát khi quản lý xác nhận khắc phục và kiểm tra lại; không tự loại SKU chỉ vì lãi gộp giảm. |
| Giới hạn | Có phản hồi không đồng nghĩa khiếu nại. Đánh giá kho và hủy cần bổ sung dữ liệu nhập, tồn và biên bản hủy. |

[Số liệu căn cứ hành động](../data/action_baselines.csv).

## Chốt kiểm tra và trách nhiệm của con người

Đối soát dòng: **{number(quality['raw'])} = {number(quality['clean'])} sạch + {number(quality['quarantine'])} cách ly + {number(quality['duplicates'])} dư lặp**. Giữ {number(quality['outliers'])} ngoại lai hợp lệ. Sau nối có {number(quality['enriched'])} giao dịch, chênh doanh thu {quality['join_delta']} VNĐ. Các bảng kiểm toán của lần chạy nằm trong [kiểm toán KPI](../data/independent_kpi_audit.json) và [nhật ký chạy](../data/execution_log.json).

Con người chọn đầu vào và mốc KPI, xác minh khi Gate STOP, duyệt diễn giải và quyết định hành động kinh doanh. Trên Web, sau mỗi Skill đạt kiểm tra kỹ thuật, hệ thống chờ người dùng duyệt; yêu cầu sửa hoặc từ chối sẽ dừng phiên. Bốn điểm duyệt nằm sau dữ liệu sạch, EDA, KPI và báo cáo dự thảo. CLI chạy tự động phục vụ tái lập tính toán, không tạo biên bản duyệt của con người. Phiên Web bổ sung human_review.json ghi tên khai báo, thời gian, quyết định và SHA-256 bằng chứng; chưa xác thực tài khoản hoặc lưu lịch sử lâu dài trên máy chủ.

## Phân công ba thành viên

{table(("Thành viên", "Phần việc chính", "Trách nhiệm bàn giao"), TEAM)}

Ba thành viên rà soát chéo trước khi nộp. Người chuẩn bị một phần mở bằng chứng và giải thích chỉ số, phép kiểm của phần đó khi demo. Phân công này là kế hoạch trách nhiệm của nhóm.

## Giới hạn và trạng thái bàn giao

{LIMIT}

URL triển khai được hoàn thiện ở bước riêng. Báo cáo này trình bày kết quả tính toán và nội dung để con người rà soát; không thay thế xác nhận triển khai trực tuyến hoặc biên bản duyệt chuyên môn.
"""
    (stage / "reports" / "FINAL_EXECUTIVE_REPORT.md").write_text(report, encoding="utf-8")
    (stage / "reports" / "FINAL_EXECUTIVE_REPORT.html").write_text(render_html(report, stage / "charts"), encoding="utf-8")
    return report
