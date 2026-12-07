---
name: da301-de07-data-prep
description: Chuẩn bị và đối soát giao dịch Đề 07 từ hai nguồn lịch sử, danh mục và sự kiện. Dùng khi kiểm tra lược đồ, khử trùng, cách ly hoặc thử nạp lại lô riêng.
---

# Chuẩn bị dữ liệu

## Mục tiêu

Chuẩn hóa, khử lặp và cách ly toàn bộ 48.480 dòng có truy vết. Làm giàu giao dịch bằng đúng khóa và kiểm soát từng phép nối.

## Input

source_A.csv và source_B.csv ánh xạ theo schema_mapping.json. DATA_DICTIONARY.md quy định 12 cột gồm record_id, record_date, store_id, product_id, customer_id, channel, quantity, unit_price, unit_cost, discount_rate, status và shelf_days_remaining. Ngày ISO hoặc DD/MM/YYYY, mã/kênh/trạng thái viết hoa, giá Decimal, số lượng nguyên dương, giảm giá trong [0,1]. Bảng phụ gồm units, items, parties, context, events và targets.

## Output

clean.csv có cột chuẩn, dấu vết, tháng, doanh thu, giá vốn, lãi gộp và cờ ngoại lai. quarantine.csv và duplicates.csv giữ source_file, source_row_number, reason_code, reason_detail. enriched_transactions.csv, events_agg.csv, monthly_unit_vs_target.csv, quality_before.csv, valid_outliers.csv, task2_controls.json và báo cáo Task 2.

## Cách gọi

`python3 -m skills.01_data_prep.run_prep`. Thêm `--data-dir /path/to/Du_lieu/De_07` khi nguồn nằm ngoài đường dẫn mặc định. Điểm gọi từ bộ điều phối là `build_prep(source: Path, stage: Path, *, expected_rows: int = 48480)`.

## Điều kiện kiểm tra đầu ra

Trùng tương đương giữ bản xuất hiện trước. Trùng khóa khác nội dung cách ly cả nhóm và STOP. Không điền giá, mã hoặc ngày. Giữ ngoại lai hợp lệ gắn cờ 3×IQR theo trạng thái. event_count và event_score_mean theo record_id, ngày đầu/cuối chỉ có khi có sự kiện. Các cờ trả/hoàn từ QUALITY_REPORT để NA. Kiểm tra 48.480 = sạch + cách ly + dư lặp, dấu vết duy nhất, khóa danh mục duy nhất, khóa sự kiện duy nhất, doanh thu và số giao dịch bằng nhau trước/sau nối. Chỉ tiêu nối 1:1 sau khi gộp tháng–đơn vị.

[Quy tắc Agent](../../rules/agent_rules.md) · [Thiết kế Task 1](../../outputs/reports/Task1_Architecture_and_Skills.md)
