---
name: da301-de07-eda
description: Khảo sát phân phối, ngoại lai hợp lệ và tương quan trong giao dịch Đề 07. Dùng để kiểm tra các biến giá, lượng, giảm giá, hạn dùng và phản hồi sự kiện.
---

# Khảo sát dữ liệu

## Mục tiêu

Mô tả doanh thu giao dịch hoàn tất, giải thích phân tán và đuôi phân phối, xác định quan hệ hạn–giảm giá và chuẩn bị H1/H2.

## Input

enriched_transactions.csv với record_id, status, revenue, gross_profit, shelf_days_remaining, discount_rate, month, category, store_id, unit_name, product_id, item_name, quantity, unit_price, is_valid_outlier và outlier_reason.

## Output

eda_summary_stats.csv, eda_correlation.csv, eda_outlier_examples.csv, eda_hypotheses.csv, các bảng tháng/nhóm/ngày hạn và bốn biểu đồ 300 DPI. Báo cáo Task 3 nêu rõ kỳ, mẫu số và hạn chế.

## Cách gọi

`python3 -m skills.02_eda.run_eda`. Điểm gọi từ bộ điều phối là `build_eda(data: Path, stage: Path)`.

## Điều kiện kiểm tra đầu ra

Quy ước std mẫu ddof=1. Mean có đơn vị VNĐ/giao dịch. Đếm mọi COMPLETED và công bố tổng cặp hợp lệ cộng số loại khớp N. Kiểm tra phân phối và trung vị theo ngày trước khi chọn Spearman, Pearson để đối chiếu. Trích hai ngoại lai hợp lệ theo lượng và giá trị, giữ trong mọi tổng chính. H1 giảm giá cận hạn sau phân tầng. H2 cơ cấu nhóm hàng thay đổi theo nhóm hạn.

[Quy tắc Agent](../../rules/agent_rules.md) · [Thiết kế Task 1](../../outputs/reports/Task1_Architecture_and_Skills.md)
