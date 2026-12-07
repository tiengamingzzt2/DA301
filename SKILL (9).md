---
name: da301-de07-kpi-engine
description: Tính năm KPI chung và tỷ trọng bán cận hạn của Đề 07 theo công thức ghi nhận chính thức. Dùng khi tổng hợp bán hàng hoặc đối chiếu chỉ tiêu tháng và cửa hàng.
---

# Tính KPI

## Mục tiêu

Tính đúng năm KPI chung và tỷ trọng bán cận hạn theo Mục 5. Dùng tổng thành phần ở mọi cấp.

## Input

monthly_unit_vs_target.csv tại khóa month, store_id có transaction_count, completed_count, near_completed_count, revenue, direct_cost, gross_profit và revenue_target nullable. enriched_transactions.csv để tái tổng hợp và đối chiếu.

## Output

kpi_summary.csv cho 2025, Q3-2025, Q4-2025 và kpi_monthly_unit.csv cho từng khóa. Hai bảng lưu thành phần tử/mẫu, bốn tỷ lệ có cờ khi thiếu mẫu số/chỉ tiêu. Báo cáo Task 4 có đặc tả từng KPI.

## Cách gọi

`python3 -m skills.03_kpi_engine.run_kpi`. Điểm gọi từ bộ điều phối là `build_kpi(data: Path, stage: Path)`.

## Điều kiện kiểm tra đầu ra

r của COMPLETED dùng Decimal và ROUND_HALF_UP về VNĐ, c là lượng nhân giá vốn, g = r−c. Hai trạng thái còn lại r=c=0. KPI gồm Σr, Σg, Σg/Σr, Σr/đếm COMPLETED, Σr/Σtarget cùng phạm vi và đếm COMPLETED còn ≤3 ngày chia đếm COMPLETED. Mẫu số bằng 0 hoặc thiếu chỉ tiêu trả NULL kèm cờ. Kiểm toán độc lập theo tổng và tỷ lệ trùng chính xác ở độ chính xác lưu.

[Quy tắc Agent](../../rules/agent_rules.md) · [Thiết kế Task 1](../../outputs/reports/Task1_Architecture_and_Skills.md)
