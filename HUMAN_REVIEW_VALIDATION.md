# Nghiệm thu quy trình duyệt và mốc KPI — 07/12/2026

Đã hoàn thiện ba thay đổi: bốn điểm duyệt bắt buộc trên Web, cấu hình mốc so sánh trước khi chạy, diễn giải có bằng chứng/ý nghĩa/đề xuất/giới hạn cho sáu KPI và các biểu đồ.

## Quy trình duyệt

Kiểm thử thật trên Edge xác nhận phiên dừng sau kiểm tra kỹ thuật, chưa tự chạy Skill tiếp theo và chưa có gói kết quả mới. Cấu hình bị khóa trong phiên. Phải có tên người duyệt; từ chối/yêu cầu sửa cần lý do. Đủ bốn lần duyệt mới nhận kết quả. Hủy, từ chối và yêu cầu sửa đều dừng phiên và giữ kết quả thành công trước đó.

API từ chối quyết định sai giai đoạn và phiên không tồn tại. Các kiểm thử cấp mô-đun xác nhận duyệt lặp bị chặn, ngắt kết nối đánh thức tiến trình chờ và hết thời gian sẽ dừng. [Log giao diện](../logs/browser_human_review.log), [HTTP](../logs/web_human_review.log), [pytest](../logs/pytest_human_review.log).

## Mốc KPI và insight

Đã kiểm tra so sánh Q4/Q3 và mốc mục tiêu tự nhập cho cả năm, nhập % đúng đơn vị, bắt buộc đủ sáu mốc, đánh giá theo chiều từng KPI. Có kiểm thử mốc bằng 0/âm, tỷ lệ và dữ liệu thiếu; không chia cho 0 hoặc gán tăng trưởng không hợp lệ.

Sáu KPI có số thực tế, mốc, chênh lệch, thay đổi tương đối và đánh giá đạt/chưa đạt, kèm giải thích và đề xuất. Bốn biểu đồ EDA, hai biểu đồ đóng góp trên Web và so sánh nhóm cận hạn đều có diễn giải từ bảng của phiên. Mỗi phần nêu giới hạn; liên hệ quan sát chưa được diễn giải thành quan hệ nhân quả.

## Kết quả kiểm thử

- **32/32 pytest đạt**, 41,44 giây.
- Build production Next.js đạt; TypeScript không có lỗi.
- HTTP: bộ chuẩn đủ bốn Skill/bốn Gate/bốn điểm duyệt, 47 tệp/26 CSV; thay giá nguồn A làm doanh thu tăng đúng 328 VNĐ và báo cáo cập nhật; replay 1.000 giao dịch mới chạy hai lần với cùng khóa và doanh thu, được kiểm tra trước duyệt cuối; thiếu cột dừng; chín tệp hợp lệ trong ca rollback giữ nguyên SHA-256; kiểm tra dung lượng/loại tệp/cấu hình sai đạt.
- SHA-256 của báo cáo và bằng chứng công bố khớp nguyên bản xem trước điểm duyệt cuối. Biên bản JSON được bổ sung quyết định cuối sau khi duyệt, không tự tham chiếu hash của chính nó.
- Edge: duyệt, từ chối, yêu cầu sửa, hủy, mốc tự nhập, tải ZIP, giữ kết quả trước, màn hình 390 px không tràn ngang toàn trang; không ghi nhận lỗi JavaScript.

[Log build](../logs/build_human_review.log). Script HTTP dùng quyết định ghi rõ “kiểm thử tự động”; script trình duyệt cũng khai báo người duyệt là kiểm thử. Đây là bằng chứng chức năng, không thay thế việc nhóm duyệt chuyên môn.

## Phạm vi vận hành

Tên người duyệt chưa xác thực tài khoản. Phiên chờ duyệt nằm trong RAM của một backend process, tối đa 15 phút mỗi điểm; một phiên giữ lượt xử lý cả lúc chờ duyệt. Tải lại trang, đóng kết nối hoặc khởi động lại backend sẽ yêu cầu chạy lại. Cần tải biên bản/ZIP để giữ lịch sử. Insight dùng Python và quy tắc diễn giải, chưa có API AI/LLM. URL công khai vẫn được xử lý ở bước riêng.

[Hướng dẫn sử dụng chi tiết](HUMAN_REVIEW_AND_KPI_GUIDE.md).
