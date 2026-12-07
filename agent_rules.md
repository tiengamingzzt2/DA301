# Quy tắc bắt buộc của Agent DA301 Đề 07

## R1 — Toàn bộ dữ liệu qua Python

Xử lý 100% **48.480 dòng** lịch sử từ `source_A.csv` và `source_B.csv` bằng Python (Pandas/NumPy/SciPy). Cấm dùng mẫu thay cho dữ liệu đầy đủ khi tính toán. Cấm đưa dữ liệu thô vào prompt để LLM tự cộng.

## R2 — Bảo toàn dữ liệu gốc và ghi nguyên tử

Chỉ đọc `Du_lieu/De_07/`. Mọi lần chạy tạo kết quả phải ghi vào thư mục riêng của lần chạy trong `outputs/staging/` trước. Chỉ công bố sang `outputs/data/` bằng thao tác nguyên tử sau khi toàn bộ kiểm tra hợp lệ. Nếu lần chạy lỗi, giữ nguyên bộ kết quả hợp lệ trước đó.

## R3 — Đối soát 100% và truy vết

Bắt buộc thỏa mãn `raw_rows == clean_rows + quarantine_rows + duplicate_rows`. Mỗi dòng nguồn thuộc đúng một tập kết quả. Mọi dòng trong `quarantine.csv` và `duplicates.csv` phải có `source_file`, `source_row_number`, `reason_code` và `reason_detail`. `source_row_number` dùng quy ước `source_row` của từ điển dữ liệu, bắt đầu từ 1 ở bản ghi đầu tiên sau tiêu đề.

## R4 — Không bịa dữ liệu và giữ ngoại lai hợp lệ

Cấm tự điền mã định danh, ngày tháng hoặc đơn giá còn thiếu. Giữ mọi ngoại lai hợp lệ trong `clean.csv`, gắn cờ theo dõi và giải thích tiêu chí gắn cờ.

## R5 — Chống phình dòng khi nối bảng

Tổng hợp `events.csv` về đúng một dòng cho mỗi `record_id` trước khi nối. Tổng hợp KPI theo `month` và `store_id` trước khi nối `targets.csv` hoặc `context.csv`. Kiểm tra số giao dịch và tổng doanh thu trước và sau mỗi phép nối. Cả hai phải khớp chính xác.

## R6 — Ranh giới nghiệp vụ

Dữ liệu chỉ bao phủ giao dịch bán. Cấm tính tỷ lệ hủy hàng (spoilage/waste rate) hoặc vòng quay tồn kho (inventory turnover). Mọi báo cáo phải nêu rõ giới hạn này.
