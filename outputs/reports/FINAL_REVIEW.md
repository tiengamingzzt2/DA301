# Rà soát tổng thể sản phẩm Đề 07

**Cập nhật sau bản rà soát này:** đã có bốn điểm duyệt bắt buộc, mốc KPI trước khi chạy và insight từng biểu đồ/KPI. Xem [biên bản nghiệm thu mới](HUMAN_REVIEW_VALIDATION.md) và [hướng dẫn](HUMAN_REVIEW_AND_KPI_GUIDE.md). Số lượng 21 test/43 tệp bên dưới thuộc lần rà soát trước thay đổi này.

Ngày 07/12/2026. Đánh giá theo đề bài đã cung cấp, với ba góc nhìn: vận hành kỹ thuật, người sử dụng lần đầu và giảng viên chấm bài. Các sửa đổi được chạy thử cục bộ; triển khai Internet được để lại theo yêu cầu của nhóm.

## Kiểm tra kỹ thuật

| Kiểm tra | Kết quả có bằng chứng |
|---|---|
| Pytest | **21/21 đạt trong 41,90 giây**, Python 3.12.14/Windows. Gồm chuẩn hóa, trùng/cách ly, ngoại lai, nối bảng, KPI, replay, giữ kết quả cũ, nguồn/lược đồ, gói bàn giao và ba ca diễn giải báo cáo khi số liệu thay đổi. |
| Chạy bốn Skills | Toàn bộ 48.480 dòng lịch sử đi qua bốn Skill/bốn Gate. 45.120 sạch + 2.880 cách ly + 480 dư; giữ 87 ngoại lai hợp lệ. |
| Kiểm toán KPI | 18/18 phép đối chiếu độc lập khớp cho sáu KPI trong ba kỳ. Doanh thu năm 11.885.129.350 VNĐ, lãi gộp 2.317.100.698 VNĐ. |
| So sánh quý | Lãi gộp Q4 − Q3 = −250.567.638 VNĐ. Tổng đóng góp từng chiều nhóm hàng, cửa hàng/vùng, kênh đều khớp, sai lệch 0. |
| Chất lượng sau xử lý | Tái kiểm tra 12 trường trên 45.120 dòng sạch: khuyết, mã sai và lỗi miền đều bằng 0. Bảng sau xử lý có trong báo cáo Task 2 và giao diện. |
| Web | TypeScript và production build đạt. Kiểm tra API: health/danh mục/CORS, bộ chuẩn, thay giá nguồn A, replay, thiếu cột và tệp sai loại/quá lớn. |
| Dữ liệu thay đổi | Giá nguồn A tăng trong ca thử làm doanh thu thay đổi 328 VNĐ; báo cáo Markdown/HTML thay theo phiên. |
| Replay | 45.120 → 46.120 → 46.120 khóa; hai lượt có cùng khóa và doanh thu, tách khỏi KPI lịch sử. |
| Thiếu cột | Gate 1 dừng. Kiểm thử pipeline giữ nguyên toàn bộ bảng, báo cáo, hình và log đã công bố; ca Web riêng có 9 tệp kiểm tra khớp SHA-256. |
| Gói tải | Bộ chuẩn 43 tệp, gồm 25 CSV. Các liên kết báo cáo và mã SHA-256 trong manifest được kiểm tra. Lượt HTTP chuẩn ghi nhận 6.639.268 byte SSE. |
| Hai lượt cùng dữ liệu | 24,553 giây và 12,904 giây; 25/25 CSV có cùng SHA-256. Phép đo cục bộ trong đợt rà soát, không phải cam kết thời gian trên máy chủ. |
| Nguồn gốc | Kiểm tra lại số dòng, kích thước và SHA-256 của 9 CSV; 12 tệp nguồn khớp bộ ZIP đóng gói. Nguồn gốc được giữ nguyên. |
| Slide | 12 slide, ba thành viên, ngày rà soát và số test 21/21 thống nhất. Kiểm định cấu trúc/font/năm biểu đồ với workbook và import lại đạt; đã render để kiểm tra. Chưa mở trong PowerPoint native. |

[Log pytest](../logs/pytest_final_review.log), [log pipeline](../logs/pipeline_final_review.log), [log HTTP](../logs/web_final_review.log), [log build](../logs/build_final_review.log), [log benchmark](../logs/benchmark_final_review.log), [log nguồn](../logs/source_final_review.log).

## Góc nhìn người dùng lần đầu

| Tình huống đã kiểm tra | Phát hiện và sửa |
|---|---|
| Chưa biết bắt đầu | Thêm hướng dẫn ngay đầu trang: chọn bộ chuẩn, chạy Agent, xem KPI và tải báo cáo; nói rõ bộ chuẩn đã có đủ dữ liệu. |
| Chọn B rồi chọn A | Đã tái hiện lỗi vẫn giữ chế độ B. Sửa suy luận tên tệp để luôn chuyển đúng A/B; hiện số dòng và kiểu cột cần có. |
| Chọn tệp sai thay tệp trước | Đã tái hiện việc giữ tệp trước đó. Tệp sai loại/rỗng/quá lớn nay xóa lựa chọn cũ; bấm chạy yêu cầu chọn lại CSV. |
| Mất kết nối sau lần chạy thành công | Đã tái hiện nhãn vẫn là Hoàn tất. Nay ghi lỗi vào phiên, hiện trạng thái dừng, ghi rõ kết quả cũ thuộc phiên nào và giữ tệp hợp lệ. |
| Lần đầu mở khi API chưa kết nối | Nút chạy bị khóa và có nút kiểm tra lại kết nối; kết nối phục hồi được mà không phải tải lại trang. |
| Không biết mở tệp nào trong 43 tệp | Đưa báo cáo điều hành HTML, bảng KPI chính và ZIP thành các nút dễ thấy; bảng/bằng chứng chi tiết nằm trong phần mở rộng. |
| Đọc giải thích trên điện thoại | Cột diễn giải xuống dòng và căn trái; bảng số rộng cuộn trong vùng riêng. |

Các ca chọn nguồn, tệp sai, mất mạng và phục hồi kết nối được kiểm thử giao diện với phản hồi API thật đã ghi lại; lỗi mạng được chủ động mô phỏng. Lượt demo thực tế riêng chạy lại từ nút Chạy Agent, xem bảng, tải ZIP/CSV/HTML và thử replay/thiếu cột.

[Bằng chứng tái hiện trước sửa](../logs/review_reproduced.log), [kiểm thử trải nghiệm](../logs/usability_final_review.log), [demo thực tế](../logs/browser_final_review.log).

Kiểm tra sau cùng: **244 liên kết nội bộ trên 16 tài liệu không thiếu đích**. [Log kiểm tra liên kết](../logs/links_final_review.log).

## Góc nhìn giảng viên chấm theo đề

Không quy đổi điểm vì đề cung cấp không kèm trọng số hoặc thang chấm chi tiết. Các mục “có bằng chứng” dưới đây áp dụng cho hồ sơ và bản chạy cục bộ.

| Yêu cầu | Đánh giá | Bằng chứng chính |
|---|---|---|
| Task 1: kiến trúc, đầu vào/ra, công cụ, ít nhất ba chốt GO/STOP | Có bằng chứng | [Kiến trúc và bốn Gate](Task1_Architecture_and_Skills.md) |
| Ít nhất bốn Skills có mục tiêu, input/output, cách gọi và kiểm tra | Có bằng chứng | [Prep](../../skills/01_data_prep/SKILL.md), [EDA](../../skills/02_eda/SKILL.md), [KPI](../../skills/03_kpi_engine/SKILL.md), [chẩn đoán](../../skills/04_diagnostic_engine/SKILL.md) |
| Phân công theo ba thành viên thực tế | Có bảng phân công | [Kiến trúc](Task1_Architecture_and_Skills.md), [báo cáo điều hành](FINAL_EXECUTIVE_REPORT.md) |
| Task 2: dùng đủ nguồn và bảng phụ; đọc từ điển/ánh xạ | Có bằng chứng | [Manifest nguồn](../../Du_lieu/De_07/manifest.json), [log nguồn](../logs/source_final_review.log) |
| Chuẩn hóa, khuyết, mã sai, lặp, ngoại lai; chất lượng trước/sau | Có bằng chứng; đã làm rõ bảng sau xử lý | [Báo cáo Task 2](Task2_Data_Quality_Report.md) |
| Clean/quarantine/duplicates, dấu vết, lý do và cân bằng dòng | Có bằng chứng | [Clean](../data/clean.csv), [quarantine](../data/quarantine.csv), [duplicates](../data/duplicates.csv) |
| Giữ ngoại lai hợp lệ, không tự điền giá/mã/ngày | Có bằng chứng | [Ngoại lai hợp lệ](../data/valid_outliers.csv), [test](../../tests/test_agent_pipeline.py) |
| Gom events trước nối, tổng hợp tháng–cửa hàng trước đối chiếu chỉ tiêu | Có bằng chứng | [Sự kiện gộp](../data/events_agg.csv), [tháng–cửa hàng](../data/monthly_unit_vs_target.csv) |
| Task 3: tám thống kê, đơn vị, tập COMPLETED, ddof và diễn giải | Có bằng chứng | [Báo cáo EDA](Task3_EDA_Report.md), [thống kê](../data/eda_summary_stats.csv) |
| Bốn biểu đồ đủ phân phối, tháng, nhóm và quan hệ hai biến | Có bằng chứng | [Báo cáo EDA và hình](Task3_EDA_Report.md) |
| Spearman/Pearson có lý do, số cặp, giới hạn; hai ngoại lai, hai giả thuyết | Có bằng chứng | [Tương quan](../data/eda_correlation.csv), [ngoại lai](../data/eda_outlier_examples.csv), [giả thuyết](../data/eda_hypotheses.csv) |
| Task 4: năm KPI chung và tỷ trọng bán cận hạn; công thức/tử mẫu/NA | Có bằng chứng | [Báo cáo Task 4](Task4_KPI_and_Diagnostic_Report.md), [KPI](../data/kpi_summary.csv) |
| Q3/Q4 năm 2025, ít nhất hai chiều đóng góp, từng chiều khớp tổng | Có bằng chứng | [Nhóm hàng](../data/gp_variance_by_category.csv), [cửa hàng/vùng](../data/gp_variance_by_store_region.csv), [kênh](../data/gp_variance_by_channel.csv) |
| Kiểm hai giả thuyết và so sánh ≤3/>3 ngày, nêu giới hạn kho/hủy | Có bằng chứng | [Kiểm định](../data/hypothesis_tests.csv), [so sánh cận hạn](../data/near_expiry_comparison.csv) |
| Task 5: ít nhất tám test có bằng chứng; kiểm toán độc lập ít nhất ba KPI | Có bằng chứng | [Hồ sơ kiểm thử](Task5_Testing_and_Audit_Report.md), [21 test](../logs/pytest_final_review.log), [18 đối soát KPI](../data/independent_kpi_audit.json) |
| Replay hai lần, thiếu cột giữ kết quả, lỗi trước/sau, thời gian hai lượt | Có bằng chứng | [Hồ sơ Task 5](Task5_Testing_and_Audit_Report.md), [benchmark mới](../data/benchmark.json) |
| Ba insight có số liệu và hai hành động đủ đối tượng/cách làm/KPI/giới hạn | Có bằng chứng | [Báo cáo điều hành](FINAL_EXECUTIVE_REPORT.md), [căn cứ hành động](../data/action_baselines.csv) |
| Slide và mỗi thành viên giải thích phần việc | Có slide và phân vai; nhóm cần luyện trình bày thực tế | [Dàn ý](PRESENTATION_SLIDES_OUTLINE.md) |
| URL cho giảng viên chọn dữ liệu, kích hoạt xử lý và xem/tải kết quả | **Chưa nghiệm thu Internet** | [Trạng thái truy cập](../../THONG_TIN_TRUY_CAP.md), [hướng dẫn triển khai](../../DEPLOY_GUIDE.md) |

## Những việc còn cần nhóm thực hiện trước khi nộp

1. Hoàn tất URL công khai và kiểm tra từ cửa sổ chưa đăng nhập: cả frontend và backend cùng hoạt động, chạy dữ liệu mới và tải được kết quả. Đây là điều kiện bắt buộc của đề; bản chạy cục bộ và báo cáo làm sẵn chưa thay thế được.
2. Ba thành viên luyện giải thích đúng phần việc: nguồn/dấu vết và nối bảng; Mean/Median/std/Spearman; ROUND_HALF_UP, tỷ lệ của tổng, replay và giới hạn suy luận. Bảng phân công là kế hoạch trách nhiệm, nhóm cần xác nhận phù hợp với phần việc thực tế của mình.
3. Khi demo, mở báo cáo HTML hoặc KPI trước, sau đó mới mở bảng và bằng chứng chi tiết nếu giảng viên yêu cầu. Các ngưỡng thử giảm giá là đề xuất cần người quản lý duyệt, chưa phải tác động đã chứng minh.

Trong các luồng đã kiểm tra, chưa ghi nhận lỗi làm sai các KPI của bộ chuẩn. Các lỗi giao diện và diễn giải phát hiện trong đợt rà soát đã được sửa và bổ sung kiểm tra hồi quy. Kết luận này không bao gồm nghiệm thu URL công khai hay thao tác trong ứng dụng PowerPoint native.
