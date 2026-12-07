# Task 3 — Khảo sát giao dịch hoàn tất

## Phân phối doanh thu mỗi giao dịch

| Thống kê | Giá trị |
| --- | --- |
| n (giao dịch) | 39.834,00 |
| Mean | 298.366,45 |
| Median | 258.084,00 |
| Std | 397.216,79 |
| Min | 34.450,00 |
| Max | 19.266.000,00 |
| P25 | 142.936,00 |
| P75 | 393.432,00 |

### Ý nghĩa từng chỉ số trên giao dịch COMPLETED

| Chỉ số | Giá trị | Diễn giải |
| --- | --- | --- |
| Số quan sát | 39.834 | Số giao dịch COMPLETED được dùng để tính các thống kê bên dưới. |
| Mean | 298.366,45 | Doanh thu bình quân một giao dịch hoàn tất, VNĐ/giao dịch; các đơn lớn có thể kéo mức này lên. |
| Median | 258.084,00 | Mốc giữa của doanh thu: ít nhất 50% giao dịch không vượt mốc này và ít nhất 50% không thấp hơn mốc này. |
| Độ lệch chuẩn mẫu | 397.216,79 | Đo mức phân tán quanh Mean bằng VNĐ, dùng ddof=1. Giá trị lớn cho thấy bình quân chưa mô tả đủ độ biến động; đây không phải khoảng doanh thu bảo đảm. |
| Min | 34.450 | Doanh thu nhỏ nhất quan sát được trong giao dịch hoàn tất, VNĐ/giao dịch; không phải ngưỡng giá bán đề xuất. |
| Max | 19.266.000 | Doanh thu lớn nhất quan sát được, VNĐ/giao dịch; kiểm tra dấu vết và tính hợp lệ trước khi dùng để lập kế hoạch. |
| P25 | 142.936 | Phân vị 25% của doanh thu, VNĐ/giao dịch: khoảng một phần tư giao dịch nằm ở hoặc dưới mốc này. |
| P75 | 393.432 | Phân vị 75% của doanh thu, VNĐ/giao dịch: khoảng ba phần tư giao dịch nằm ở hoặc dưới mốc này. Khoảng P25–P75 mô tả nửa giữa của phân phối. |

Đơn vị tiền là VNĐ/giao dịch. Trên 39.834 giao dịch, Mean chênh Median 40.282,45 VNĐ. Skewness 25,381 đo mức bất đối xứng. Nhóm 399 giao dịch lớn nhất đóng góp 6,68% doanh thu. Trong phép kiểm tra độ nhạy riêng, Mean của phần còn lại là 281.256,56 VNĐ. Điều này cho thấy ảnh hưởng của các đơn giá trị cao lên bình quân.

Độ lệch chuẩn mẫu 397.216,79 VNĐ dùng ddof=1 vì dùng các giao dịch quan sát trong năm làm cơ sở đánh giá biến động cho vận hành tương lai. Một nửa giao dịch nằm giữa 142.936 và 393.432 VNĐ. Độ phân tán toàn tập lớn hơn khoảng giá trị thường gặp, nên phân bổ mục tiêu giá trị đơn cần theo dõi riêng các đơn lớn và mức điển hình của từng cửa hàng.

## Hạn còn lại và giảm giá

Có 39.834 cặp hợp lệ trong 39.834 giao dịch COMPLETED. Loại 0 dòng thiếu một trong hai biến. Hạn còn lại có 15 mức, giảm giá có 24 mức. Skewness lần lượt 0,001 và 0,735, excess kurtosis lần lượt -1,206 và -0,214. Trung vị theo ngày trong biểu đồ có 0 bước tăng, 1 bước giảm và 13 bước bằng nhau.

Chọn Spearman vì hạn là số nguyên có nhiều đồng hạng, phân phối giảm giá lệch và đường trung vị theo ngày có thể đổi độ dốc. Spearman ρ = -0,55550, p < 10⁻³⁰⁰. Liên hệ nghịch, mức mạnh. Pearson đối chiếu r = -0,59998. Hệ số toàn chuỗi có thể che khác biệt theo nhóm hàng, cửa hàng và khuyến mại. Dữ liệu quan sát chỉ hỗ trợ đánh giá đồng biến/nghịch biến. P-value giao dịch được dùng để mô tả vì giao dịch có thể phụ thuộc trong cùng một cửa hàng.

## Hai giao dịch cần theo dõi

| Mã | Cửa hàng | Mặt hàng | SL | Đơn giá (VNĐ) | Giảm giá | Doanh thu (VNĐ) | Ngày còn | Lý do |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D07-010941 | U017 Cửa hàng 17 | P113 Mặt hàng 113 | 150 | 123.500 | 10,00% | 16.672.500 | 7 | quantity ngoài [-4, 10] theo ngưỡng 3×IQR của COMPLETED \| revenue ngoài [-608552, 1.14492e+06] theo ngưỡng 3×IQR của COMPLETED |
| D07-019277 | U019 Cửa hàng 19 | P078 Mặt hàng 078 | 150 | 135.200 | 5,00% | 19.266.000 | 13 | quantity ngoài [-4, 10] theo ngưỡng 3×IQR của COMPLETED \| revenue ngoài [-608552, 1.14492e+06] theo ngưỡng 3×IQR của COMPLETED |

Các dòng trên có số lượng nguyên dương, giá bán và giá vốn hợp lệ, tỷ lệ giảm giá trong miền và mã nối được danh mục. Nên đối chiếu quy mô đơn lớn với lịch bán của cửa hàng khi dùng số bình quân để lập kế hoạch.

## Biểu đồ

![Phân phối doanh thu](../charts/01_revenue_distribution.png)

![Xu hướng doanh thu và lợi nhuận gộp](../charts/02_monthly_trend.png)

![So sánh nhóm hàng](../charts/03_group_comparison.png)

![Hạn còn lại và giảm giá](../charts/04_shelf_life_vs_discount.png)

## Hai giả thuyết chuyển sang Task 4

| Mã | Giả thuyết | Phép kiểm định dự kiến |
| --- | --- | --- |
| H1 | Giao dịch cận hạn có mức giảm giá cao hơn ngay cả khi đối chiếu trong cùng cửa hàng và nhóm hàng. | Hiệu giảm giá cận hạn trừ bình thường trong từng cửa hàng–nhóm hàng. Gộp hiệu về một giá trị/cửa hàng trước kiểm định dấu. |
| H2 | Cơ cấu nhóm hàng của giao dịch cận hạn khác cơ cấu nhóm hàng của giao dịch bình thường. | Chi-square bảng 2×K của giao dịch COMPLETED. Báo Cramér V và tỷ trọng từng nhóm hàng. |

## Phạm vi

Dữ liệu chỉ bao phủ giao dịch bán và sự kiện phản hồi chất lượng. Thiếu dữ liệu nhập kho, tồn đầu/cuối kỳ và biên bản hủy hàng. Tỷ lệ hủy hàng và vòng quay tồn kho nằm ngoài phạm vi phân tích.
