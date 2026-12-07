# Task 2 — Chất lượng dữ liệu và đối soát

## Chất lượng trước xử lý

Toàn bộ 48.480 dòng được đọc dưới dạng văn bản CSV trước khi chuẩn hóa. Kiểu bên dưới là kiểu của các giá trị chuyển đổi hợp lệ. Các lỗi tính theo trường có thể đồng thời xuất hiện trên cùng một dòng.

| Cột | Kiểu nguồn | Kiểu sau đọc | Khuyết | Tỷ lệ | Mã ngoài danh mục | Sai khác |
| --- | --- | --- | --- | --- | --- | --- |
| record_id | CSV text | {'str': 48480} | 0 | 0,00% | 0 | 0 |
| record_date | CSV text | {'str': 48000} | 0 | 0,00% | 0 | 480 |
| store_id | CSV text | {'str': 48000} | 480 | 0,99% | 0 | 0 |
| product_id | CSV text | {'str': 48000} | 0 | 0,00% | 480 | 0 |
| customer_id | CSV text | {'str': 48480} | 0 | 0,00% | 0 | 0 |
| channel | CSV text | {'str': 48480} | 0 | 0,00% | 0 | 0 |
| quantity | CSV text | {'int': 48000} | 0 | 0,00% | 0 | 480 |
| unit_price | CSV text | {'Decimal': 48000} | 0 | 0,00% | 0 | 480 |
| unit_cost | CSV text | {'Decimal': 48480} | 0 | 0,00% | 0 | 0 |
| discount_rate | CSV text | {'Decimal': 48000} | 0 | 0,00% | 0 | 480 |
| status | CSV text | {'str': 48480} | 0 | 0,00% | 0 | 0 |
| shelf_days_remaining | CSV text | {'int': 48480} | 0 | 0,00% | 0 | 0 |

Có 480 bản dư tương đương sau khi chuẩn hóa khóa và giá trị. Trên các dòng đạt miền giá trị trước khử lặp, 88 dòng có ít nhất một giá trị nằm ngoài ngưỡng 3×IQR theo trạng thái.

## Kết quả sau xử lý

| Tập dữ liệu | Số dòng |
| --- | --- |
| Nguồn A | 24000 |
| Nguồn B | 24480 |
| Tổng đầu vào | 48480 |
| Hợp lệ | 45120 |
| Cách ly | 2880 |
| Dư lặp | 480 |
| Sau làm giàu | 45120 |
| Ngoại lai hợp lệ giữ lại | 87 |

Tái kiểm tra từng trường trên toàn bộ 45.120 giao dịch sạch sau chuẩn hóa và khử lặp. Khuyết, mã sai và các lỗi miền được đếm lại từ tập sạch, không lấy bằng cách trừ tổng lỗi đầu vào.

| Cột | Kiểu sau xử lý | Khuyết sau | Mã sai sau | Lỗi khác sau |
| --- | --- | --- | --- | --- |
| record_id | {'str': 45120} | 0 | 0 | 0 |
| record_date | {'str': 45120} | 0 | 0 | 0 |
| store_id | {'str': 45120} | 0 | 0 | 0 |
| product_id | {'str': 45120} | 0 | 0 | 0 |
| customer_id | {'str': 45120} | 0 | 0 | 0 |
| channel | {'str': 45120} | 0 | 0 | 0 |
| quantity | {'int': 45120} | 0 | 0 | 0 |
| unit_price | {'Decimal': 45120} | 0 | 0 | 0 |
| unit_cost | {'Decimal': 45120} | 0 | 0 | 0 |
| discount_rate | {'Decimal': 45120} | 0 | 0 | 0 |
| status | {'str': 45120} | 0 | 0 | 0 |
| shelf_days_remaining | {'int': 45120} | 0 | 0 | 0 |

| Tập | Mã lý do | Số dòng |
| --- | --- | --- |
| Cách ly | OUT_OF_DOMAIN | 960 |
| Cách ly | INVALID_REFERENCE | 480 |
| Cách ly | INVALID_NUMBER | 480 |
| Cách ly | INVALID_DATE | 480 |
| Cách ly | MISSING_REQUIRED | 480 |
| Dư lặp | EXACT_DUPLICATE | 480 |

Giữ cả ba trạng thái hợp lệ. Mỗi dòng cách ly hoặc dư lặp có tệp nguồn, số bản ghi và lý do. [Cách ly](../data/quarantine.csv) · [Dư lặp](../data/duplicates.csv)

## Ngoại lai hợp lệ giữ lại

| Giao dịch | Tệp | Dòng | Doanh thu (VNĐ) | Cờ |
| --- | --- | --- | --- | --- |
| D07-019277 | source_A.csv | 9639 | 19.266.000 | quantity ngoài [-4, 10] theo ngưỡng 3×IQR của COMPLETED \| revenue ngoài [-608552, 1.14492e+06] theo ngưỡng 3×IQR của COMPLETED |
| D07-039075 | source_A.csv | 19538 | 18.846.000 | quantity ngoài [-4, 10] theo ngưỡng 3×IQR của COMPLETED \| revenue ngoài [-608552, 1.14492e+06] theo ngưỡng 3×IQR của COMPLETED |
| D07-018235 | source_A.csv | 9118 | 17.604.600 | quantity ngoài [-4, 10] theo ngưỡng 3×IQR của COMPLETED \| revenue ngoài [-608552, 1.14492e+06] theo ngưỡng 3×IQR của COMPLETED |
| D07-010941 | source_A.csv | 5471 | 16.672.500 | quantity ngoài [-4, 10] theo ngưỡng 3×IQR của COMPLETED \| revenue ngoài [-608552, 1.14492e+06] theo ngưỡng 3×IQR của COMPLETED |
| D07-010420 | source_B.csv | 5210 | 16.249.440 | quantity ngoài [-4, 10] theo ngưỡng 3×IQR của COMPLETED \| revenue ngoài [-608552, 1.14492e+06] theo ngưỡng 3×IQR của COMPLETED |
| D07-014588 | source_B.csv | 7294 | 15.358.320 | quantity ngoài [-4, 10] theo ngưỡng 3×IQR của COMPLETED \| revenue ngoài [-608552, 1.14492e+06] theo ngưỡng 3×IQR của COMPLETED |
| D07-020840 | source_B.csv | 10420 | 13.813.800 | quantity ngoài [-4, 10] theo ngưỡng 3×IQR của COMPLETED \| revenue ngoài [-608552, 1.14492e+06] theo ngưỡng 3×IQR của COMPLETED |
| D07-041680 | source_B.csv | 20840 | 13.513.500 | quantity ngoài [-4, 10] theo ngưỡng 3×IQR của COMPLETED \| revenue ngoài [-608552, 1.14492e+06] theo ngưỡng 3×IQR của COMPLETED |
| D07-029176 | source_B.csv | 14588 | 13.502.400 | quantity ngoài [-4, 10] theo ngưỡng 3×IQR của COMPLETED \| revenue ngoài [-608552, 1.14492e+06] theo ngưỡng 3×IQR của COMPLETED |
| D07-045848 | source_B.csv | 22924 | 13.386.600 | quantity ngoài [-4, 10] theo ngưỡng 3×IQR của COMPLETED \| revenue ngoài [-608552, 1.14492e+06] theo ngưỡng 3×IQR của COMPLETED |

[Toàn bộ danh sách ngoại lai hợp lệ](../data/valid_outliers.csv)

## Gate 2 — Anti-Fanout

| Bước nối | Giao dịch trước | Giao dịch sau | Doanh thu trước (VNĐ) | Doanh thu sau (VNĐ) | Sai lệch |
| --- | --- | --- | --- | --- | --- |
| units.csv | 45120 | 45120 | 11885129350 | 11885129350 | 0 |
| items.csv | 45120 | 45120 | 11885129350 | 11885129350 | 0 |
| parties.csv | 45120 | 45120 | 11885129350 | 11885129350 | 0 |
| context.csv | 45120 | 45120 | 11885129350 | 11885129350 | 0 |
| events_agg | 45120 | 45120 | 11885129350 | 11885129350 | 0 |
| targets.csv (tháng–đơn vị) | 45120 | 45120 | 11885129350 | 11885129350 | 0 |
| context.csv (tháng–đơn vị) | 45120 | 45120 | 11885129350 | 11885129350 | 0 |

72.485 sự kiện về 36.231 khóa giao dịch. Có 2.176 khóa sự kiện nằm ngoài tập sạch. Ngày sự kiện đầu/cuối và điểm trung bình chỉ có khi có sự kiện. Từ điển chỉ quy định QUALITY_REPORT nên hai cờ trả hàng và hoàn tiền từ sự kiện để NA. Có 0 khóa tháng–đơn vị thiếu chỉ tiêu và 0 giao dịch thiếu bối cảnh sau nối. Gate 2 đạt, tổng chỉ tiêu được bảo toàn và sai lệch doanh thu sau nối bằng 0 VNĐ.

## Phạm vi dữ liệu

Dữ liệu chỉ bao phủ giao dịch bán và sự kiện phản hồi chất lượng. Thiếu dữ liệu nhập kho, tồn đầu/cuối kỳ và biên bản hủy hàng. Tỷ lệ hủy hàng và vòng quay tồn kho nằm ngoài phạm vi phân tích.
