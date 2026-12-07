# Hồ sơ nộp giữa môn DA301 · Đề 07

**Tươi Mỗi Ngày · Phân tích hiệu quả bán hàng và rủi ro hạn sử dụng**

Mở [README](README.md) để xem demo ba bước, lệnh chạy lại và checklist theo đề.

| Nhóm sản phẩm | Hồ sơ trong gói | Tình trạng |
|---|---|---|
| 1. Agent, hướng dẫn truy cập, mã và dữ liệu gốc | [Hướng dẫn triển khai](DEPLOY_ONLINE.md) · [Bộ điều phối](agent_core/pipeline.py) · [Kiến trúc và bốn Skills](outputs/reports/Task1_Architecture_and_Skills.md) · [Manifest nguồn](Du_lieu/De_07/manifest.json) · [Bằng chứng online](outputs/logs/vercel_exact_domain.json) | Đã triển khai Web trên Vercel và API Python trên Render, kiểm thử đủ bốn bước duyệt và tải ZIP qua phiên chưa đăng nhập. Mã, cấu hình, thư viện và nguồn có đủ. |
| 2. Dữ liệu, phân tích và kiểm thử | [Bảng sạch](outputs/data/clean.csv) · [Cách ly](outputs/data/quarantine.csv) · [Bản dư](outputs/data/duplicates.csv) · [Chất lượng](outputs/reports/Task2_Data_Quality_Report.md) · [EDA và biểu đồ](outputs/reports/Task3_EDA_Report.md) · [KPI và bảng đóng góp](outputs/reports/Task4_KPI_and_Diagnostic_Report.md) · [Hồ sơ kiểm thử](outputs/reports/Task5_Testing_and_Audit_Report.md) | Đủ 48.480 dòng nguồn đã được đối soát. Có 40 kiểm thử đạt và 18 phép đối soát KPI khớp. |
| 3. Báo cáo, slide và phân công | [Báo cáo điều hành](outputs/reports/FINAL_EXECUTIVE_REPORT.md) · [Bản HTML có thể in](outputs/reports/FINAL_EXECUTIVE_REPORT.html) · [PowerPoint 12 slide](outputs/reports/DA301_De07_Thuyet_trinh_Rikkei.pptx) · [Phân vai demo](outputs/reports/PRESENTATION_SLIDES_OUTLINE.md#phân-chia-phần-nói-và-câu-hỏi-phản-biện) | Có ba phát hiện, hai hành động, slide và bảng phân công. Đã phân công Nguyễn Bắc Việt Tiến, Cung Gia Khánh và Đỗ Duy Trường. |

## URL dùng để nộp

- **URL Agent Đề 07:** https://da301-nbvt.vercel.app/ . Đã kiểm thử toàn luồng HTTPS ngày 07/12/2026; [bằng chứng](outputs/logs/vercel_exact_domain.json).
- **Quyền truy cập:** không cần đăng nhập, không cần tài khoản thử, không cần key AI. Tên người duyệt là tên khai báo, chưa xác thực danh tính.
- **Hosting:** gói Free có thể ngủ khi không có truy cập và cần thời gian khởi động lại. Không cần bật máy local. Tải ZIP trước khi tải lại trang; máy chủ khởi động lại sẽ làm mất phiên đang duyệt.

## Trước khi nộp

1. Chốt URL và thử luồng chọn bộ Đề 07, chạy Agent, xem và tải kết quả dưới quyền giảng viên.
2. Ba thành viên rà soát lại phần việc và luyện demo theo phân công đã cập nhật.
3. Tải ZIP của phiên chạy, kiểm tra đủ bảng và mở báo cáo HTML sau giải nén.
