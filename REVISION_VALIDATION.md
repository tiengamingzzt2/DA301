# Biên bản kiểm thử bản cập nhật Đề 07

Ngày 06/12/2026. Phạm vi: phân công ba thành viên, thống nhất báo cáo/giao diện, đủ bảng trong gói Web, diễn giải chỉ số và kế hoạch hành động. URL công khai được xử lý ở bước riêng theo yêu cầu của nhóm.

## Nội dung hoàn thiện

| Phần | Kết quả |
|---|---|
| Nhân sự | Nguyễn Bắc Việt Tiến: dữ liệu. Cung Gia Khánh: EDA. Đỗ Duy Trường: KPI, chẩn đoán, kiểm thử và tích hợp. Cập nhật kiến trúc, README, báo cáo và slide/ghi chú. |
| Báo cáo và giao diện | Thống nhất tên Tươi Mỗi Ngày, các tab hiện có, cách chạy và tải kết quả. Loại mô tả cũ về Bước 6, bộ lọc và lịch sử phiên chưa triển khai. Làm rõ Gate tự kiểm tra; con người xác minh khi STOP rồi chạy lại và duyệt chuyên môn bên ngoài ứng dụng. |
| Báo cáo theo dữ liệu mới | `agent_core/reporting.py` sinh lại báo cáo điều hành Markdown/HTML và `action_baselines.csv` trong cùng staging với pipeline. HTML nhúng hình để mở độc lập. |
| Đủ hồ sơ Web | Bộ chuẩn: 43 tệp, gồm 25 CSV, năm báo cáo, sáu PNG, năm JSON kiểm toán/tiến trình, log và download_manifest.json. Manifest có số byte và SHA-256 cho 42 tệp khác. |
| Diễn giải | Giải thích số quan sát, Mean, Median, std mẫu ddof=1, Min, Max, P25, P75 bằng đúng đơn vị và tập COMPLETED. Thêm phần đọc thống kê trên giao diện và báo cáo. |
| Hai hành động | Nêu căn cứ, trách nhiệm, thời gian, KPI/tử mẫu và tiêu chí mở rộng/tạm dừng. Ghi rõ các ngưỡng là đề xuất cần quản lý duyệt, chưa có tác động thực nghiệm. |
| Chạy cục bộ | Bổ sung khóa ghi Windows/POSIX và hướng dẫn PowerShell. Giữ kiến trúc Next.js + FastAPI, nguồn tách khỏi kết quả. |

## Bằng chứng chạy thử

| Phép kiểm | Kết quả và giới hạn |
|---|---|
| Nguồn | 9/9 CSV khớp số dòng, byte, SHA-256 trong manifest. 12/12 tệp nguồn khớp ZIP đóng gói; dữ liệu gốc được giữ nguyên. |
| Pytest | **18 passed in 44.90s**, Python 3.12.14 trên Windows. Hai test mới kiểm tra gói đủ bảng/hash và giữ nguyên toàn bộ tệp hợp lệ sau lỗi đầu vào. |
| Đối soát giao dịch | 48.480 = 45.120 sạch + 2.880 cách ly + 480 bản dư. Giữ 87 ngoại lai hợp lệ; sau nối vẫn 45.120 giao dịch, chênh doanh thu 0 VNĐ. |
| KPI | 18/18 đối soát độc lập của sáu KPI trong ba kỳ khớp. Doanh thu năm 11.885.129.350 VNĐ; lãi gộp 2.317.100.698 VNĐ. |
| Build Web | TypeScript và bản build production Next.js đều đạt. Cấu hình thử cục bộ gọi API localhost:8000. |
| HTTP | Health, danh mục, OpenAPI, CORS; chạy bốn Skill/bốn Gate; thay giá nguồn A làm doanh thu tăng 328 VNĐ và báo cáo đổi tương ứng; replay 1.000 bổ sung; thiếu cột dừng; từ chối tệp sai loại, thiếu và quá lớn. |
| Gói tải HTTP | Bộ chuẩn 43 artefact, 6.636.835 byte SSE trong lượt ghi log. Replay 6.680.203 byte. Đủ bảng, các liên kết báo cáo và toàn bộ SHA-256 khớp. Giới hạn phản hồi ứng dụng 16 MB. |
| Edge | Chạy Agent thật, đọc tám diễn giải thống kê, đóng góp kênh; tải ZIP/CSV tháng–cửa hàng/HTML; chạy replay và thiếu cột; giữ kết quả đã chạy. HTML mở độc lập với ba hình nhúng. Không có lỗi JavaScript. |
| ZIP tải từ trình duyệt | 43 tệp, 25 CSV; 42/42 SHA-256 và kích thước khớp manifest. CSV tải riêng giống từng byte với CSV trong ZIP. |
| Mobile | Kiểm tra ở 390 × 844 px: toàn trang không tràn ngang; bảng rộng cuộn trong vùng bảng. |
| Trục biểu đồ đóng góp | Đặt miền trục bao gồm 0 cho cả nhóm hàng và cửa hàng. Kiểm thử hồi quy dùng phản hồi API thật, xác nhận nhãn 0 và mọi thanh âm đều có chiều rộng nhìn thấy được trên mobile. |
| Hai lượt cùng dữ liệu | 18,086 giây và 12,122 giây. 25/25 CSV có cùng SHA-256. Đo cục bộ trong đợt thử, không suy ra thời gian trên dịch vụ trực tuyến. |
| PowerPoint | Giữ 12 slide, cập nhật ba người và ghi chú, thời gian hành động, 18 test và gói tải mới. Kiểm định cấu trúc, font, bảng, năm biểu đồ cùng workbook và import lại đều đạt. Render toàn bộ slide và xem từng trang; 12 ảnh từ tệp cuối khớp từng byte với ảnh đã kiểm tra. Chưa mở trong ứng dụng PowerPoint native. |

## Nhật ký và cách tái hiện

- [Pytest](../logs/pytest_revision.log): `python -m pytest -v -s tests`.
- [HTTP smoke](../logs/web_revision.log): chạy Uvicorn, sau đó `python web_app/tests/smoke_api.py --url http://127.0.0.1:8000`.
- [Trình duyệt](../logs/browser_revision.log): Edge ẩn kiểm tra tương tác và tải tệp trên production build.
- [Hồi quy biểu đồ](../logs/chart_revision.log): miền trục 0 và các thanh âm trên màn hình 390 px.
- [Pipeline](../logs/pipeline_revision.log): `python -m agent_core.pipeline`.
- [Benchmark](../logs/benchmark_revision.log): `python -m tests.benchmark_pipeline`.
- [KPI độc lập](../data/independent_kpi_audit.json), [benchmark JSON](../data/benchmark.json).

Các log trước bản sửa được giữ làm lịch sử; số test/thời gian cũ không đại diện cho lượt kiểm thử này. URL Internet và nghiệm thu dưới quyền giảng viên chưa nằm trong đợt công việc này.
