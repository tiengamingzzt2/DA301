# Task 4 — KPI và chẩn đoán

## Đặc tả và kết quả KPI toàn chuỗi năm 2025

Giao dịch COMPLETED ghi nhận doanh thu r được ROUND_HALF_UP đến VNĐ và giá vốn trực tiếp c. Hai trạng thái còn lại có r = c = 0. Tổng lợi nhuận gộp lấy r − c. Mọi tỷ lệ ở cấp cao hơn dùng tổng tử số và tổng mẫu số.

| KPI | Công thức | Đơn vị | Cấp | Tử số | Mẫu số | Xử lý mẫu số | 2025 | Ý nghĩa |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Doanh thu | Σ r | VNĐ | Giao dịch → tháng–đơn vị → chuỗi | Doanh thu COMPLETED | — | Tổng cộng, không có phép chia | 11.885.129.350 | Giá trị bán đã ghi nhận |
| Lợi nhuận gộp | Σ (r − c) | VNĐ | Giao dịch → tháng–đơn vị → chuỗi | Doanh thu trừ giá vốn trực tiếp | — | Tổng cộng, không có phép chia | 2.317.100.698 | Phần còn lại sau giá vốn trực tiếp |
| Biên lợi nhuận gộp | Σ g / Σ r | % | Tháng–đơn vị → chuỗi | Lợi nhuận gộp | Doanh thu | NULL + cờ khi mẫu số bằng 0 | 19,50% | Phần lợi nhuận gộp trên một đồng bán hàng |
| Giá trị giao dịch hoàn tất bình quân (AOV) | Σ r / COUNT(COMPLETED) | VNĐ/giao dịch | Tháng–đơn vị → chuỗi | Doanh thu | Số giao dịch COMPLETED | NULL + cờ khi mẫu số bằng 0 | 298.366,45 | Giá trị điển hình theo số bình quân của đơn hoàn tất |
| Tỷ lệ hoàn thành chỉ tiêu | Σ r / Σ target | % | Tháng–đơn vị → chuỗi | Doanh thu cùng phạm vi | Chỉ tiêu doanh thu đã đủ ở các khóa tháng–đơn vị | NULL + cờ khi mẫu số bằng 0 hoặc thiếu chỉ tiêu | 96,85% | Mức thực hiện so với kế hoạch doanh thu |
| Tỷ trọng bán cận hạn | COUNT(COMPLETED và còn ≤3 ngày) / COUNT(COMPLETED) | % | Tháng–đơn vị → chuỗi | Số giao dịch hoàn tất còn ≤3 ngày | Số giao dịch COMPLETED | NULL + cờ khi mẫu số bằng 0 | 26,13% | Mức hiện diện của giao dịch cận hạn trong lượng giao dịch hoàn tất |

## Q3 so với Q4 năm 2025

Phạm vi cùng tập cửa hàng trong danh mục và toàn bộ giao dịch hợp lệ thuộc hai quý. Δ = Q4 − Q3. % thay đổi lấy Δ/Q3, kể cả với biên lợi nhuận. Chênh biên ghi theo điểm phần trăm.

| Chỉ số | Q3 | Q4 | Δ | % thay đổi |
| --- | --- | --- | --- | --- |
| Doanh thu | 3.080.606.126 | 2.642.238.330 | -438.367.796 | -14,23% |
| Lợi nhuận gộp | 640.899.766 | 390.332.128 | -250.567.638 | -39,10% |
| Biên lợi nhuận gộp | 20,80% | 14,77% | -6,03 điểm % | -28,99% |
| Giao dịch COMPLETED | 10.167 | 9.767 | -400 | -3,93% |

| Chiều | Hướng | Nhóm | Δ lợi nhuận gộp (VNĐ) |
| --- | --- | --- | --- |
| category | Kéo giảm | VEGETABLE | -100.378.078 |
| category | Kéo giảm | MEAT | -54.099.625 |
| category | Kéo giảm | DAIRY | -51.048.405 |
| store_region | Kéo giảm | U023 / Cửa hàng 23 / NAM | -14.461.764 |
| store_region | Kéo giảm | U017 / Cửa hàng 17 / NAM | -14.075.532 |
| store_region | Kéo giảm | U008 / Cửa hàng 08 / NAM | -13.053.119 |
| channel | Kéo giảm | PHONE | -189.107.159 |
| channel | Kéo giảm | STORE | -31.547.864 |
| channel | Kéo giảm | APP | -29.912.615 |

Biến động gộp toàn chuỗi là -250.567.638 VNĐ. Mỗi chiều danh mục, cửa hàng/vùng và kênh được đối soát độc lập. Sai lệch lần lượt 0, 0, 0 VNĐ.

![Cầu nối lợi nhuận gộp](../charts/05_gp_waterfall_q3_q4.png)

## Kiểm định H1 và H2

| ID | Phép kiểm định | N | Cỡ hiệu ứng | Đơn vị | p | p Holm | Kết luận | Điều kiện |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| H1 | Kiểm định dấu một phía theo cửa hàng | 30 | 0,1798 | chênh tỷ lệ giảm giá | 9.313e-10 | 1.863e-09 | Ủng hộ | 120 cặp cửa hàng–nhóm hàng, 30 cửa hàng đủ cặp, 30 hiệu dương |
| H2 | Chi-square cơ cấu nhóm hàng × nhóm hạn | 39834 | 0,0050 | Cramér V | 0.8005 | 0.8005 | Chưa đủ bằng chứng ủng hộ | df=3, tần số kỳ vọng nhỏ nhất=2549.32 |

H1 so sánh giảm giá trong cùng cửa hàng và nhóm sản phẩm rồi gộp về một hiệu cho mỗi cửa hàng. H2 so sánh cơ cấu nhóm hàng của các giao dịch hoàn tất. Kết luận dựa trên p hiệu chỉnh Holm ở mức 0,05. Kiểm định H2 theo giao dịch có thể đánh giá thấp sai số khi đơn cùng cửa hàng phụ thuộc nhau. Các liên hệ quan sát có thể chịu ảnh hưởng của mùa vụ và khuyến mại.

## Giao dịch cận hạn

| Nhóm hạn | Tất cả | COMPLETED | Tỷ trọng DT | Giảm giá TB | Biên gộp | RETURNED | Có sự kiện |
| --- | --- | --- | --- | --- | --- | --- | --- |
| near | 11817 | 10410 | 22,21% | 25,92% | 4,94% | 4,85% | 76,08% |
| normal | 33303 | 29424 | 77,79% | 7,91% | 23,65% | 5,02% | 75,26% |

| Nhóm hàng | Cận hạn | Cơ cấu cận hạn | Bình thường | Cơ cấu bình thường |
| --- | --- | --- | --- | --- |
| DAIRY | 2626 | 25,23% | 7359 | 25,01% |
| FRUIT | 2576 | 24,75% | 7179 | 24,40% |
| MEAT | 2619 | 25,16% | 7488 | 25,45% |
| VEGETABLE | 2589 | 24,87% | 7398 | 25,14% |

Doanh thu, giảm giá và cơ cấu nhóm hàng tính trên COMPLETED. Tỷ lệ RETURNED theo trạng thái bán và tỷ lệ có phản hồi chất lượng tính trên mọi trạng thái hợp lệ trong từng nhóm. Các sự kiện chỉ mang mã QUALITY_REPORT. Tỷ lệ trả hàng và hoàn tiền suy từ sự kiện là NA.

![So sánh giao dịch cận hạn](../charts/06_near_expiry_comparison.png)

## Giới hạn dữ liệu

Dữ liệu chỉ bao phủ giao dịch bán và sự kiện phản hồi chất lượng. Thiếu dữ liệu nhập kho, tồn đầu/cuối kỳ và biên bản hủy hàng. Tỷ lệ hủy hàng và vòng quay tồn kho nằm ngoài phạm vi phân tích.
