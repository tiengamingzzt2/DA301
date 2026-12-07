# Duyệt theo giai đoạn, mốc KPI và diễn giải biểu đồ

Bản Web ngày 07/12/2026 có bốn điểm duyệt bắt buộc. Kiểm tra kỹ thuật đạt chỉ cho phép mở điểm duyệt; hệ thống chờ người dùng quyết định trước khi chạy Skill tiếp theo hoặc công bố kết quả.

## Cách chạy

1. Mở localhost, chọn bộ chuẩn hoặc CSV thay thế đúng lược đồ.
2. Chọn cách so sánh KPI trước khi chạy: hai quý Q3/Q4 cùng độ dài, hoặc mốc mục tiêu tự nhập cho quý/cả năm. Nhập đủ sáu mốc và chọn chiều đánh giá cho từng KPI. Các tỷ lệ nhập theo %, ví dụ 20 là 20%.
3. Bấm Chạy Agent. Cấu hình được cố định trong phiên.
4. Đọc bằng chứng ở từng điểm dừng, nhập/chọn tên người duyệt, ghi nhận xét rồi chọn quyết định.
5. Sau duyệt cuối, tải ZIP để giữ kết quả. Tải lại trang sẽ mất phiên trên trình duyệt.

| Điểm duyệt | Bằng chứng trước quyết định | Điều cần người dùng xác nhận |
|---|---|---|
| 1. Dữ liệu sạch | Cân bằng dòng, sai lệch doanh thu khi nối, hồ sơ chất lượng, mẫu dòng cách ly và dư lặp | Có chấp nhận quy tắc xử lý và phạm vi dữ liệu được giữ lại không? |
| 2. EDA | Thống kê, bốn biểu đồ, quan sát, ý nghĩa, đề xuất và giới hạn | Diễn giải có phù hợp dữ liệu và đủ cơ sở đặt giả thuyết không? |
| 3. KPI | Sáu KPI, kiểm toán độc lập, mốc đã chốt, chênh lệch và đánh giá đạt/chưa đạt | Mốc và chiều mục tiêu có phù hợp bối cảnh? Kết quả có được diễn giải đúng không? |
| 4. Báo cáo và công bố | Báo cáo dự thảo đầy đủ, phân rã lợi nhuận, cận hạn, đề xuất; replay nếu có | Kết luận, giới hạn và đề xuất đã đủ để công bố bộ kết quả chưa? |

Bảng xem trước hiển thị tối đa 50 dòng và ghi rõ tổng số dòng. SHA-256 được tính trên tệp đầy đủ. Các biểu đồ ở điểm duyệt dùng PNG của chính phiên; sau công bố có biểu đồ tương tác trên Web.

## Quyết định duyệt

- **Duyệt và tiếp tục:** chuyển sang giai đoạn tiếp theo; tại điểm 4 cho phép đóng gói kết quả.
- **Yêu cầu sửa:** cần lý do, dừng phiên. Sửa đầu vào/mốc bên ngoài rồi chạy lại từ đầu.
- **Từ chối và dừng:** cần lý do, dừng phiên, giữ kết quả thành công trước đó trên trình duyệt.
- **Hủy phiên:** đóng phiên đang chạy/chờ duyệt. Mỗi điểm chờ tối đa 15 phút; hết thời gian hoặc ngắt kết nối sẽ hủy phiên.

Kiểm tra kỹ thuật lỗi sẽ dừng trước điểm duyệt. Người dùng không thể bấm duyệt để bỏ qua sai lược đồ, sai đối soát hoặc kiểm toán thất bại. KPI “chưa đạt mốc” là kết quả kinh doanh để rà soát, không đồng nghĩa lỗi tính toán; người duyệt có thể chấp nhận một báo cáo mô tả kết quả kinh doanh chưa đạt.

## Đọc so sánh KPI

Mốc quý lấy từ dữ liệu của cùng phiên. Mốc tự nhập là mục tiêu do người dùng cung cấp, không phải tăng trưởng đã quan sát qua thời gian. Các chỉ số gốc của đề, targets.csv và so sánh Q3–Q4 vẫn được giữ để đối chiếu yêu cầu bài thi.

Chênh lệch = thực tế − mốc. Với tỷ lệ, chênh lệch hiển thị theo **điểm phần trăm**. Thay đổi tương đối = chênh lệch / mốc khi mốc dương; mốc bằng 0, âm hoặc thiếu dữ liệu trả NA. “Đạt” áp dụng theo chiều đã chọn, bao gồm trường hợp bằng mốc. Mặc định năm KPI đầu có chiều cao hơn tốt hơn; tỷ trọng giao dịch cận hạn có chiều thấp hơn tốt hơn. Người dùng cần xác nhận chiều cận hạn theo chính sách, biên lợi nhuận và cơ cấu hàng.

So sánh hai quý chưa điều chỉnh mùa vụ; không tự chứng minh nguyên nhân biến động. Chưa có dữ liệu tồn kho hoặc hủy hàng để kết luận giảm lãng phí. Tỷ trọng doanh thu cận hạn khác tỷ trọng số giao dịch cận hạn.

## Hồ sơ và giới hạn vận hành

Phiên Web chuẩn có **47 tệp, 26 CSV**, gồm bốn tệp bổ sung: `data/benchmark_comparison.csv`, `data/decision_support.json`, `data/human_review.json`, `reports/DECISION_SUPPORT_REPORT.md`. Báo cáo điều hành HTML/Markdown chứa thêm mốc, diễn giải và thông tin duyệt. ZIP replay thường có thêm hai tệp. Biên bản hiện tại cũng tải được từ phần Biên bản duyệt, kể cả phiên bị từ chối/yêu cầu sửa.

Tên người duyệt là tên khai báo, chưa xác thực tài khoản. Biên bản có thời gian UTC, quyết định, nhận xét, giai đoạn và mã SHA-256 của các bằng chứng được xem trước. Biên bản không phải chữ ký điện tử. Trạng thái chờ nằm trong RAM, dùng một backend process/worker; một phiên chiếm lượt xử lý cả khi chờ duyệt. Chưa có cơ sở dữ liệu lịch sử hoặc cơ chế tiếp tục phiên sau khi tải lại trang/khởi động lại máy chủ.

CLI tiếp tục chạy tự động phục vụ tái lập và kiểm thử, không sinh biên bản phê duyệt chuyên môn. Những lần duyệt bởi script kiểm thử được ghi rõ là kiểm thử tự động. Nội dung insight được tính từ bảng của phiên và quy tắc Python; chưa tích hợp API AI/LLM.

URL công khai vẫn ở bước triển khai riêng theo quyết định trước đó.
