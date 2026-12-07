# Hiệu quả bán hàng và rủi ro hạn sử dụng

**Tươi Mỗi Ngày, DA301 Đề 07. Báo cáo điều hành từ kết quả của lần chạy này.**

Dữ liệu giả lập năm 2025, cùng phạm vi 30 cửa hàng khi so sánh Q3 (07–09) và Q4 (10–12). Tiền tính bằng VNĐ. Replay tháng 01/2026 chỉ dùng kiểm thử trên bản sao trạng thái.

## Cách sử dụng sản phẩm

Chọn bộ chuẩn Đề 07 hoặc CSV thay nguồn A/B, bấm **Chạy Agent (4 Skills)**, theo dõi các Gate và xem **Chất lượng dữ liệu**, **EDA & biểu đồ**, **KPI & chẩn đoán**. Mục **Kiểm thử trực tiếp** thử replay và thiếu cột. Mục **Tải kết quả** cung cấp các bảng, báo cáo và ZIP của phiên chạy.

Kết quả hiện tại được giữ trong phiên trình duyệt. Tải ZIP trước khi tải lại trang. Báo cáo HTML này mở độc lập, có hình nhúng và nút in; các liên kết tới CSV hoạt động khi giải nén cả gói và giữ cấu trúc thư mục.

## Sáu KPI toàn chuỗi năm 2025

| KPI | Giá trị | Đơn vị |
| --- | --- | --- |
| Doanh thu | 11.885.129.350 | VNĐ |
| Lợi nhuận gộp | 2.317.100.698 | VNĐ |
| Biên lợi nhuận gộp | 19,50% | % |
| Giá trị giao dịch hoàn tất bình quân | 298.366,45 | VNĐ/giao dịch |
| Tỷ lệ hoàn thành chỉ tiêu | 96,85% | % |
| Tỷ trọng bán cận hạn | 26,13% | % |

Doanh thu ghi nhận trên COMPLETED sau giảm giá và làm tròn từng giao dịch theo ROUND_HALF_UP. Giá vốn ghi nhận bằng lượng nhân giá vốn đơn vị. CANCELLED và RETURNED có doanh thu và giá vốn ghi nhận bằng 0 theo đề. Biên gộp là tỷ lệ của tổng; AOV chia cho 39.834 giao dịch hoàn tất; hoàn thành chỉ tiêu chia cho 12.271.337.479 VNĐ chỉ tiêu cùng phạm vi. Mẫu số 0 hoặc thiếu chỉ tiêu trả NA kèm lý do.

## Ba phát hiện có bằng chứng

### 1. Biến động lợi nhuận gộp tập trung ở một số nhóm hàng và cửa hàng

| Chỉ số | Q3/2025 | Q4/2025 | Chênh lệch Q4 − Q3 |
| --- | --- | --- | --- |
| Doanh thu | 3.080.606.126 | 2.642.238.330 | -438.367.796 |
| Lợi nhuận gộp | 640.899.766 | 390.332.128 | -250.567.638 |
| Biên gộp | 20,80% | 14,77% | -6,03 điểm % |

Lợi nhuận gộp thay đổi **-250.567.638 VNĐ**, tương ứng **-39,10%**. Nhóm có độ lớn đóng góp cao nhất là **Rau củ**, chênh **-100.378.078 VNĐ**. Đây là phân rã đóng góp kế toán, chưa xác định nguyên nhân.

| Cửa hàng | Vùng | Chênh lợi nhuận gộp (VNĐ) |
| --- | --- | --- |
| U023 | NAM | -14.461.764 |
| U017 | NAM | -14.075.532 |
| U008 | NAM | -13.053.119 |

Từng chiều nhóm hàng, cửa hàng/vùng và kênh được đối soát độc lập; không cộng các chiều thành một tổng.
[Bảng nhóm hàng](../data/gp_variance_by_category.csv), [bảng cửa hàng](../data/gp_variance_by_store_region.csv), [bảng kênh](../data/gp_variance_by_channel.csv).

![Cầu nối lợi nhuận gộp](../charts/05_gp_waterfall_q3_q4.png)

### 2. Phân phối doanh thu và ảnh hưởng của giao dịch lớn

| Chỉ số | Giá trị | Ý nghĩa trong bộ dữ liệu |
| --- | --- | --- |
| Số quan sát | 39.834 | Số giao dịch COMPLETED được dùng để tính các thống kê bên dưới. |
| Mean | 298.366,45 | Doanh thu bình quân một giao dịch hoàn tất, VNĐ/giao dịch; các đơn lớn có thể kéo mức này lên. |
| Median | 258.084,00 | Mốc giữa của doanh thu: ít nhất 50% giao dịch không vượt mốc này và ít nhất 50% không thấp hơn mốc này. |
| Độ lệch chuẩn mẫu | 397.216,79 | Đo mức phân tán quanh Mean bằng VNĐ, dùng ddof=1. Giá trị lớn cho thấy bình quân chưa mô tả đủ độ biến động; đây không phải khoảng doanh thu bảo đảm. |
| Min | 34.450 | Doanh thu nhỏ nhất quan sát được trong giao dịch hoàn tất, VNĐ/giao dịch; không phải ngưỡng giá bán đề xuất. |
| Max | 19.266.000 | Doanh thu lớn nhất quan sát được, VNĐ/giao dịch; kiểm tra dấu vết và tính hợp lệ trước khi dùng để lập kế hoạch. |
| P25 | 142.936 | Phân vị 25% của doanh thu, VNĐ/giao dịch: khoảng một phần tư giao dịch nằm ở hoặc dưới mốc này. |
| P75 | 393.432 | Phân vị 75% của doanh thu, VNĐ/giao dịch: khoảng ba phần tư giao dịch nằm ở hoặc dưới mốc này. Khoảng P25–P75 mô tả nửa giữa của phân phối. |

Mean cao hơn Median **40.282,45 VNĐ/giao dịch**. Nhóm 399 giao dịch lớn nhất đóng góp 6,68% doanh thu. Độ lệch chuẩn bằng 133,13% Mean, thể hiện mức phân tán của doanh thu quanh bình quân. Ngoại lai hợp lệ vẫn được giữ trong kết quả chính; phép thử loại tạm nhóm trên chỉ nhằm đánh giá độ nhạy.
[Bảng thống kê](../data/eda_summary_stats.csv), [hai ngoại lai minh họa](../data/eda_outlier_examples.csv).

![Phân phối doanh thu](../charts/01_revenue_distribution.png)

### 3. Đặc điểm giao dịch cận hạn và mức giảm giá

Spearman ρ = **-0,55550**, trên **39.834 cặp COMPLETED hợp lệ**. Hệ số âm thể hiện liên hệ nghịch giữa số ngày còn hạn và mức giảm giá. Tương quan quan sát chịu ảnh hưởng của cơ cấu hàng, mùa vụ và khuyến mại; không chứng minh tác động nhân quả của giảm giá.

| Chỉ số | Cận hạn ≤3 ngày | Bình thường >3 ngày |
| --- | --- | --- |
| Tỷ trọng doanh thu | 22,21% | 77,79% |
| Giảm giá bình quân | 25,92% | 7,91% |
| Biên gộp | 4,94% | 23,65% |
| Tỷ lệ trạng thái RETURNED | 4,85% | 5,02% |
| Tỷ lệ có phản hồi chất lượng | 76,08% | 75,26% |

Giảm giá, doanh thu và biên gộp dùng COMPLETED. Tỷ lệ RETURNED và tỷ lệ có QUALITY_REPORT dùng mọi giao dịch hợp lệ của từng nhóm. QUALITY_REPORT là phản hồi, cần đọc nội dung trước khi kết luận có vấn đề chất lượng.

| Giả thuyết | p Holm | Kết luận |
| --- | --- | --- |
| H1 | 1.863e-09 | Ủng hộ |
| H2 | 0.8005 | Chưa đủ bằng chứng ủng hộ |

[So sánh hai nhóm hạn](../data/near_expiry_comparison.csv), [cơ cấu nhóm hàng](../data/near_expiry_product_mix.csv), [kiểm định](../data/hypothesis_tests.csv).
![So sánh hai nhóm hạn](../charts/06_near_expiry_comparison.png)

## Hai hành động đề xuất để quản lý xem xét

Đây là kế hoạch thử nghiệm, chưa phải tác động đã được chứng minh. Thời gian và ngưỡng quyết định dưới đây là đề xuất cần người quản lý phê duyệt trước khi thực hiện.

### 1. Thử ngưỡng giảm giá rau củ cận hạn tại U017 và U023

| Nội dung | Kế hoạch |
|---|---|
| Căn cứ | U017 có biên gộp rau củ cận hạn -3,52% trên 83 giao dịch hoàn tất; lãi gộp rau củ U023 thay đổi -7.256.864 VNĐ giữa hai quý. |
| Phụ trách | Quản lý kinh doanh phê duyệt chính sách. Đỗ Duy Trường lập bảng theo dõi, Cung Gia Khánh đánh giá nhóm so sánh, Nguyễn Bắc Việt Tiến kiểm tra đầu vào. |
| Thực hiện | Tuần 1 chọn SKU, khung giờ và nhóm so sánh tương đương, chốt biên gộp tối thiểu theo giá vốn thực tế. Tuần 2–5 thử chính sách và rà soát hàng tuần; giữ nguyên quy định an toàn thực phẩm. |
| KPI và mẫu số | Lãi gộp/giao dịch = tổng lãi gộp chia số COMPLETED; biên gộp = tổng lãi gộp chia doanh thu. Theo dõi số COMPLETED, giảm giá và RETURNED chia mọi giao dịch hợp lệ của từng nhóm thử/so sánh. |
| Tiêu chí đề xuất | Chỉ xem xét mở rộng khi lãi gộp/giao dịch cao hơn nhóm so sánh, số COMPLETED không giảm quá 5%, tỷ lệ RETURNED không tăng quá 0,5 điểm %. Nếu không đạt hoặc có phản ánh chất lượng cần xác minh, tạm dừng để quản lý rà soát. |
| Giới hạn | Cần kiểm soát giá vốn, khuyến mại và mùa vụ; đủ số quan sát trước khi kết luận. Không suy ra hiệu quả hàng hủy hoặc tồn kho từ dữ liệu bán. |

### 2. Rà soát thịt tại U008 và rau củ tại U023

| Nội dung | Kế hoạch |
|---|---|
| Căn cứ | Lãi gộp thịt U008 thay đổi -5.582.105 VNĐ; rau củ U023 thay đổi -7.256.864 VNĐ giữa hai quý. Biến động là dấu hiệu để kiểm tra, chưa phải bằng chứng chất lượng kém. |
| Phụ trách | Nguyễn Bắc Việt Tiến đối chiếu dấu vết, Cung Gia Khánh tổng hợp phản hồi và cơ cấu, Đỗ Duy Trường theo dõi KPI; quản lý cửa hàng xác minh lô và quyết định khắc phục. |
| Thực hiện | Trong 5 ngày làm việc, rà soát SKU, giá vốn, giảm giá, RETURNED và nội dung QUALITY_REPORT; kiểm tra hồ sơ lô và bảo quản tại cửa hàng. Theo dõi lại 2 tuần sau khắc phục. |
| KPI và mẫu số | Lãi gộp và biên gộp theo SKU/cửa hàng; RETURNED và tỷ lệ có QUALITY_REPORT chia mọi giao dịch hợp lệ của cùng nhóm và kỳ. |
| Tiêu chí đề xuất | Mọi trường hợp được chọn phải có dấu vết và kết luận xác minh trong 5 ngày. Chỉ đóng rà soát khi quản lý xác nhận khắc phục và kiểm tra lại; không tự loại SKU chỉ vì lãi gộp giảm. |
| Giới hạn | Có phản hồi không đồng nghĩa khiếu nại. Đánh giá kho và hủy cần bổ sung dữ liệu nhập, tồn và biên bản hủy. |

[Số liệu căn cứ hành động](../data/action_baselines.csv).

## Chốt kiểm tra và trách nhiệm của con người

Đối soát dòng: **48.480 = 45.120 sạch + 2.880 cách ly + 480 dư lặp**. Giữ 87 ngoại lai hợp lệ. Sau nối có 45.120 giao dịch, chênh doanh thu 0 VNĐ. Các bảng kiểm toán của lần chạy nằm trong [kiểm toán KPI](../data/independent_kpi_audit.json) và [nhật ký chạy](../data/execution_log.json).

Con người chọn đầu vào và mốc KPI, xác minh khi Gate STOP, duyệt diễn giải và quyết định hành động kinh doanh. Trên Web, sau mỗi Skill đạt kiểm tra kỹ thuật, hệ thống chờ người dùng duyệt; yêu cầu sửa hoặc từ chối sẽ dừng phiên. Bốn điểm duyệt nằm sau dữ liệu sạch, EDA, KPI và báo cáo dự thảo. CLI chạy tự động phục vụ tái lập tính toán, không tạo biên bản duyệt của con người. Phiên Web bổ sung human_review.json ghi tên khai báo, thời gian, quyết định và SHA-256 bằng chứng; chưa xác thực tài khoản hoặc lưu lịch sử lâu dài trên máy chủ.

## Phân công ba thành viên

| Thành viên | Phần việc chính | Trách nhiệm bàn giao |
| --- | --- | --- |
| Nguyễn Bắc Việt Tiến | Dữ liệu | Chuẩn hóa, cách ly, khử lặp, nối bảng và đối soát nguồn; kiểm tra dữ liệu đầu vào khi Agent dừng. |
| Cung Gia Khánh | EDA | Thống kê, biểu đồ, ngoại lai và giả thuyết; rà soát ý nghĩa và giới hạn của các kết luận. |
| Đỗ Duy Trường | KPI, chẩn đoán và tích hợp | Sáu KPI, kiểm toán, phân rã lợi nhuận, kiểm thử, Web và đóng gói; tổng hợp báo cáo để nhóm cùng duyệt. |

Ba thành viên rà soát chéo trước khi nộp. Người chuẩn bị một phần mở bằng chứng và giải thích chỉ số, phép kiểm của phần đó khi demo. Phân công này là kế hoạch trách nhiệm của nhóm.

## Giới hạn và trạng thái bàn giao

Dữ liệu chỉ bao phủ giao dịch bán và sự kiện phản hồi chất lượng. Thiếu dữ liệu nhập kho, tồn đầu/cuối kỳ và biên bản hủy hàng. Tỷ lệ hủy hàng và vòng quay tồn kho nằm ngoài phạm vi phân tích.

URL triển khai được hoàn thiện ở bước riêng. Báo cáo này trình bày kết quả tính toán và nội dung để con người rà soát; không thay thế xác nhận triển khai trực tuyến hoặc biên bản duyệt chuyên môn.
