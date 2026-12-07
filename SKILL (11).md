---
name: da301-de07-diagnostic-engine
description: Chẩn đoán chênh lệch KPI quý III và quý IV năm 2025 của Đề 07. Dùng khi phân rã đóng góp theo cửa hàng, vùng, nhóm hàng, kênh hoặc phân khúc.
---

# Chẩn đoán và kiểm định

## Mục tiêu

So sánh Q3/Q4 trên cùng phạm vi, tìm nguồn biến động lãi gộp, so sánh nhóm hạn và kiểm định H1/H2.

## Input

enriched_transactions.csv, kpi_summary.csv và eda_hypotheses.csv. Các trường tháng, cửa hàng/vùng, nhóm hàng, kênh, hạn, giảm giá, trạng thái, doanh thu, lãi gộp và đếm sự kiện.

## Output

quarter_comparison.csv, gp_variance_by_category.csv, gp_variance_by_store_region.csv, gp_variance_by_channel.csv, near_expiry_comparison.csv, near_expiry_product_mix.csv, hypothesis_tests.csv, hai PNG và báo cáo Task 4.

## Cách gọi

`python3 -m skills.04_diagnostic_engine.run_diagnostic`. Điểm gọi từ bộ điều phối là `build_diagnostic(data: Path, stage: Path)`.

## Điều kiện kiểm tra đầu ra

Q3 tháng 07–09 và Q4 tháng 10–12/2025. Chênh lệch Q4−Q3, tỷ lệ dùng cơ sở Q3, NA khi mẫu số bằng 0. Mỗi chiều đóng góp riêng phải khớp chính xác ΔGP. Hai nhóm ≤3/>3 ngày phân hoạch giao dịch. H1 kiểm định dấu theo cửa hàng sau ghép nhóm hàng. H2 chi-square và Cramér V. Hiệu chỉnh Holm. Tỷ lệ RETURNED là trạng thái bán. Tỷ lệ có phản hồi đếm record_id có event_count>0, trả/hoàn theo sự kiện để NA. Báo cáo ghi giới hạn tồn kho và hủy hàng.

[Quy tắc Agent](../../rules/agent_rules.md) · [Thiết kế Task 1](../../outputs/reports/Task1_Architecture_and_Skills.md)
