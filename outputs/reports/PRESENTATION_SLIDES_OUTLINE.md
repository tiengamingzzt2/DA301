# Dàn ý thuyết trình · DA301 Đề 07

**Tươi Mỗi Ngày — Hiệu quả bán hàng và rủi ro hạn sử dụng**

Dàn ý gồm **12 slide**, tham chiếu tệp `[RE] Brand guideline(1).pptx`. Giữ khổ 16:9, bìa tím đậm và logo Rikkei Education của mẫu. Các trang phân tích dùng nền trắng, tiêu đề tím đậm và bố cục biểu đồ đi cùng phần giải thích. Dùng đỏ cho mức giảm hoặc điểm cần chú ý. Số trang mẫu dưới đây tính từ đầu tệp PPTX. Các gạch đầu dòng là nội dung và lời dẫn đề xuất, có thể chuyển bớt sang ghi chú khi dựng slide.

Các số liệu lấy từ [báo cáo điều hành](FINAL_EXECUTIVE_REPORT.md) và các bảng đã đối soát trong `outputs/`. Nhóm gồm Nguyễn Bắc Việt Tiến phụ trách dữ liệu, Cung Gia Khánh phụ trách EDA, Đỗ Duy Trường phụ trách KPI, chẩn đoán và tích hợp. URL demo `[DÁN_URL_VERCEL_TẠI_ĐÂY]` điền sau khi kiểm tra quyền truy cập. [README chấm điểm](../../README.md)

## Slide 01 — Tươi Mỗi Ngày

**Bố cục mẫu 1** · Bìa tím đậm, logo góc trên trái, tiêu đề khổ lớn và dòng phụ ngay dưới.

- Giới thiệu phân tích hiệu quả bán hàng và rủi ro hạn sử dụng của Tươi Mỗi Ngày.
- Nêu kỳ giao dịch tháng 01–12/2025 và thông tin DA301 Đề 07.
- Mở bằng hai câu hỏi về lợi nhuận gộp Q3–Q4 và đặc điểm giao dịch cận hạn.

**Hình** · Dùng nền bìa và logo của mẫu.

**Người nói · Nguyễn Bắc Việt Tiến** · Giới thiệu nhóm và phạm vi trước khi mở phần nội dung.

## Slide 02 — Nội dung thuyết trình

**Bố cục mẫu 3** · Khối tím bên trái, bốn mục ở cột trắng bên phải.

- Kết luận điều hành và cách Agent kiểm soát dữ liệu (slide 3–4).
- Thống kê, KPI và nguồn biến động lợi nhuận gộp (slide 5–7).
- Giao dịch cận hạn, kiểm định và hành động đề xuất (slide 8–10).
- Demo, kiểm thử và bàn giao hồ sơ (slide 11–12).

**Hình** · Danh mục theo bố cục mẫu, dùng hai cột cho phần và số slide.

**Người nói · Nguyễn Bắc Việt Tiến** · Chuyển thẳng sang kết luận rồi giải thích bằng chứng ở các slide sau.

## Slide 03 — Q4 giảm lãi gộp 250,57 triệu VNĐ

**Bố cục mẫu 11** · Số chính cỡ lớn bên trái, hai kết luận ngắn bên phải.

- Lãi gộp Q4 giảm 39,10% so với Q3. Cả 30 cửa hàng và 4 nhóm hàng đều có biến động âm.
- Rau củ giảm 100,38 triệu VNĐ, lớn nhất trong các nhóm hàng. U023, U017 và U008 lần lượt là ba cửa hàng có mức giảm lớn nhất.
- Cận hạn chiếm 26,13% giao dịch hoàn tất. Biên gộp của nhóm cận hạn là 4,94%, thấp hơn mức 23,65% của nhóm còn hơn 3 ngày.

**Hình** · Khối số liệu nổi bật `−250,57 triệu VNĐ` và cặp nhãn `4,94% / 23,65%`. [Đối chiếu quý](../data/quarter_comparison.csv) · [So sánh cận hạn](../data/near_expiry_comparison.csv)

**Người nói · Nguyễn Bắc Việt Tiến** · Trả lời hai câu hỏi ngay đầu bài. Chuyển sang chất lượng dữ liệu làm cơ sở cho kết luận.

## Slide 04 — Agent đối soát đủ 48.480 dòng

**Bố cục mẫu 5** · Bốn khối ở trái cho các Skill, khối bên phải cho phép đối soát và kết quả nối.

- Agent điều phối bốn Skill Python trên hai nguồn lịch sử của Đề 07.
- Điều kiện kiểm tra lần lượt là lược đồ, đối soát và chống nhân dòng, kiểm toán KPI và thống kê, giới hạn nghiệp vụ.
- **48.480 = 45.120 sạch + 2.880 cách ly + 480 dư lặp**. Đánh dấu 87 ngoại lai hợp lệ và giữ trong tập sạch.
- Gom 72.485 sự kiện thành 36.231 khóa giao dịch. Sau nối giữ nguyên 45.120 dòng và doanh thu chênh 0 VNĐ.

**Hình** · Sơ đồ bốn Skill và bốn Gate thu gọn từ [kiến trúc Agent](Task1_Architecture_and_Skills.md). [Báo cáo chất lượng](Task2_Data_Quality_Report.md)

**Người nói · Nguyễn Bắc Việt Tiến** · Chỉ ra điều kiện Agent dừng và cách giữ kết quả đã công bố. Bàn giao cho Cung Gia Khánh.

## Slide 05 — Đơn lớn kéo doanh thu bình quân lên

**Bố cục mẫu 7** · Biểu đồ bên trái, chú giải thống kê và hàm ý bên phải.

- Trên 39.834 giao dịch hoàn tất, Mean là 298.366,45 VNĐ và Median là 258.084 VNĐ mỗi giao dịch.
- Độ lệch chuẩn mẫu là 397.216,79 VNĐ (`ddof=1`). Nửa giữa giao dịch nằm trong khoảng 142.936–393.432 VNĐ.
- 399 giao dịch lớn nhất đóng góp 6,68% doanh thu. Dùng Median và P25–P75 để mô tả mặt bằng thông thường, đồng thời theo dõi đơn lớn.

**Biểu đồ** · [01 — Phân phối doanh thu mỗi giao dịch](../charts/01_revenue_distribution.png). [Bảng thống kê](../data/eda_summary_stats.csv)

**Người nói · Cung Gia Khánh** · Giải thích đuôi phải trên biểu đồ và nguyên tắc giữ ngoại lai hợp lệ. Mời Đỗ Duy Trường nối phần AOV với các KPI còn lại.

## Slide 06 — Sáu KPI toàn chuỗi năm 2025

**Bố cục mẫu 6** · Bảng số liệu bên trái, xu hướng theo tháng bên phải.

- Doanh thu đạt **11.885.129.350 VNĐ**, lợi nhuận gộp đạt **2.317.100.698 VNĐ** và biên gộp đạt **19,50%**.
- AOV **298.366,45 VNĐ** phản ánh bình quân mỗi đơn hoàn tất. Doanh thu đạt **96,85%** chỉ tiêu cùng kỳ.
- Tỷ trọng bán cận hạn **26,13%**, với tử số 10.410 giao dịch hoàn tất còn tối đa 3 ngày và mẫu số 39.834 giao dịch hoàn tất.
- Chỉ tiêu được nối sau khi tổng hợp theo tháng và cửa hàng. Tỷ lệ có mẫu số bằng 0 được ghi `NA` và kèm lý do.

**Biểu đồ** · [02 — Doanh thu và lợi nhuận gộp theo tháng](../charts/02_monthly_trend.png). Dùng [KPI theo kỳ](../data/kpi_summary.csv) để dựng bảng đúng đơn vị.

**Người nói · Đỗ Duy Trường** · Nêu tử số và mẫu số của từng tỷ lệ. Giải thích vai trò của doanh thu, giá vốn và chỉ tiêu rồi nối sang phân rã lợi nhuận.

## Slide 07 — Rau củ đóng góp phần giảm lãi gộp lớn nhất

**Bố cục mẫu 7** · Waterfall ở trái, xếp hạng cửa hàng ở phải.

- Lợi nhuận gộp giảm từ 640,90 xuống 390,33 triệu VNĐ. Doanh thu giảm 14,23% và biên gộp giảm 6,03 điểm phần trăm.
- Rau củ giảm 100,38 triệu VNĐ, chiếm 40,06% tổng mức giảm lợi nhuận gộp.
- U023 giảm 14,46 triệu VNĐ, U017 giảm 14,08 triệu VNĐ và U008 giảm 13,05 triệu VNĐ.
- Tổng đóng góp của từng chiều nhóm hàng, cửa hàng và kênh đều khớp biến động toàn chuỗi, sai lệch 0 VNĐ.

**Biểu đồ** · [05 — Cầu nối lợi nhuận gộp Q3–Q4](../charts/05_gp_waterfall_q3_q4.png). Thêm bảng chọn lọc từ [đóng góp theo cửa hàng](../data/gp_variance_by_store_region.csv).

**Người nói · Đỗ Duy Trường** · Lần theo các thanh đến tổng chênh lệch. Giải thích mỗi chiều là một cách phân rã của cùng một biến động, rồi mời Cung Gia Khánh trình bày nhóm hạn.

## Slide 08 — Cận hạn giảm giá sâu và biên gộp thấp

**Bố cục mẫu 11** · Làm nổi bật tỷ trọng giao dịch cận hạn ở trái, đặt so sánh hai nhóm ở phải.

- Cận hạn được xác định tại thời điểm bán, với số ngày còn hạn tối đa 3 ngày.
- Nhóm cận hạn có 10.410 giao dịch hoàn tất, tạo 22,21% doanh thu. Nhóm trên 3 ngày có 29.424 giao dịch hoàn tất.
- Giảm giá bình quân là 25,92% ở nhóm cận hạn và 7,91% ở nhóm bình thường. Biên gộp tương ứng là 4,94% và 23,65%.
- Đọc `RETURNED` theo trạng thái bán. Đọc `QUALITY_REPORT` theo phản hồi chất lượng với mẫu số là tất cả giao dịch hợp lệ trong nhóm.

**Biểu đồ** · [06 — So sánh giao dịch cận hạn và bình thường](../charts/06_near_expiry_comparison.png). [Bảng số liệu và mẫu số](../data/near_expiry_comparison.csv)

**Người nói · Cung Gia Khánh** · Tách tỷ trọng giao dịch và tỷ trọng doanh thu. Nêu giới hạn dữ liệu kho trước khi chuyển sang kiểm định.

## Slide 09 — Hạn còn ít thường đi kèm mức giảm giá cao hơn

**Bố cục mẫu 6** · Biểu đồ bên phải, hệ số và kết quả H1/H2 bên trái.

- Spearman ρ = −0,55550 với 39.834 cặp giao dịch hoàn tất hợp lệ. Dấu âm cho biết hai biến thường dịch chuyển trái chiều.
- H1 về mức giảm giá được ủng hộ khi so sánh trong cùng cửa hàng và nhóm hàng, với p Holm xấp xỉ 1,86 × 10⁻⁹.
- H2 về khác biệt cơ cấu nhóm hàng chưa đủ bằng chứng ủng hộ, với p Holm = 0,8005.
- Dùng liên hệ quan sát để chọn nơi thử chính sách. Hiệu quả can thiệp cần nhóm so sánh và kiểm soát khuyến mại, mùa vụ, giá vốn.

**Biểu đồ** · [04 — Hạn sử dụng và mức giảm giá](../charts/04_shelf_life_vs_discount.png). [Hệ số tương quan](../data/eda_correlation.csv) · [Chi tiết kiểm định](../data/hypothesis_tests.csv)

**Người nói · Cung Gia Khánh** · Giải thích chọn Spearman khi biến ngày là rời rạc và giảm giá có nhiều giá trị đồng hạng. Chuyển cho Đỗ Duy Trường đề xuất thử nghiệm.

## Slide 10 — Hai hành động ưu tiên

**Bố cục mẫu 10** · Hai cột hành động, mỗi cột trình bày đối tượng, thực hiện, KPI và giới hạn.

- Thử ngưỡng giảm giá rau củ cận hạn tại U017 và U023. So sánh các SKU và khung bán tương đương, theo dõi lãi gộp giao dịch, biên gộp và tỷ trọng bán cận hạn.
- Rà soát thịt tại U008 và rau củ tại U023. Đối chiếu giá vốn, mức giảm giá, trạng thái trả hàng và phản hồi chất lượng theo SKU.
- U017 có biên gộp rau củ cận hạn −3,52%. Lãi gộp thịt tại U008 giảm 5,58 triệu VNĐ giữa hai quý.
- Tuần 1 chuẩn bị, tuần 2–5 thử giảm giá. Ngưỡng đề xuất cần quản lý duyệt: lãi gộp/giao dịch cao hơn nhóm so sánh, số COMPLETED không giảm quá 5%, RETURNED không tăng quá 0,5 điểm %.
- Rà soát chất lượng trong 5 ngày làm việc, theo dõi 2 tuần sau khắc phục. Để đánh giá tồn kho hoặc hàng hủy, bổ sung nhập kho, tồn đầu/cuối kỳ và biên bản hủy hàng. Xác minh phản hồi chất lượng trước khi thay đổi danh mục.

**Hình** · Bảng hai đề xuất, mỗi cột trích một số định vị từ [căn cứ hành động theo nhóm và cửa hàng](../data/action_baselines.csv). [Điều kiện thử trong báo cáo điều hành](FINAL_EXECUTIVE_REPORT.md#hai-hành-động-đề-xuất)

**Người nói · Đỗ Duy Trường** · Đề nghị thử ở phạm vi đã nêu, xác định KPI và điều kiện đánh giá trước khi trình diễn Agent.

## Slide 11 — Nghiệm thu qua demo Agent

**Bố cục mẫu 9** · Khung trình diễn phía trên, ba khối kết quả kiểm tra phía dưới.

- Chọn bộ chuẩn Đề 07 và chạy bốn Skill. Chờ các Gate hoàn tất rồi đọc phương trình đối soát dòng ở tab Chất lượng dữ liệu.
- Mở tab EDA và KPI, di chuột trên biểu đồ để xem số liệu, rồi tải một CSV hoặc gói ZIP của phiên chạy.
- Trước khi chạy, đặt mốc KPI. Demo bốn điểm duyệt: dữ liệu sạch, EDA, KPI, báo cáo dự thảo; chỉ duyệt mới chuyển bước. Chỉ ra insight và đề xuất cho từng biểu đồ/KPI.
- Chạy kiểm thử replay và ca CSV thiếu `unit_price`. Replay lượt hai có cùng 46.120 khóa. Ca thiếu cột dừng ở Gate 1 và giữ SHA-256 của kết quả đã công bố.
- Hồ sơ rà soát 07/12/2026 ghi nhận **32/32 test đạt** và **18/18 đối soát KPI độc lập khớp**. Gói chuẩn Web có 47 tệp, gồm 26 CSV, báo cáo Markdown/HTML và danh mục SHA-256.

**Hình** · Chiếu trực tiếp URL Agent. Chuẩn bị mở [bằng chứng kiểm thử](Task5_Testing_and_Audit_Report.md) và [log Web Agent](../logs/web_agent_smoke.log) khi cần đối chiếu.

**Người nói · Đỗ Duy Trường điều phối** · Nguyễn Bắc Việt Tiến chọn nguồn và chỉ Gate, Cung Gia Khánh thao tác tab EDA. Đỗ Duy Trường kiểm tra KPI, chạy kiểm thử và tải ZIP. Mở báo cáo HTML và bảng KPI tháng–cửa hàng sau giải nén.

## Slide 12 — Kết luận và phản biện

**Bố cục mẫu 12** · Nền trắng và logo Rikkei Education, giữ phần cuối tối giản.

- Chốt đề xuất thử ngưỡng giảm giá và rà soát hai nhóm hàng tại các cửa hàng ưu tiên.
- Dùng cùng kỳ, đơn vị và mẫu số khi đọc số liệu. Phạm vi đánh giá là bán hàng và phản hồi chất lượng.
- Mời giảng viên chọn một KPI hoặc một Gate để đối chiếu trực tiếp trên URL và trong hồ sơ bàn giao.

**Hình** · Logo của mẫu và địa chỉ Agent. Gắn liên kết tới [báo cáo nghiệm thu HTML](FINAL_EXECUTIVE_REPORT.html) hoặc [bảng hướng dẫn chấm điểm](../../README.md).

**Người nói · Đỗ Duy Trường** · Mời phản biện. Mỗi thành viên trả lời theo phần việc và mở bằng chứng tương ứng.

## Phân chia phần nói và câu hỏi phản biện

| Thành viên | Slide và thao tác demo | Câu hỏi cần giải thích |
|---|---|---|
| Nguyễn Bắc Việt Tiến | Slide 1–4. Tại slide 11, chọn nguồn, chạy Agent và mở đối soát dòng. | Vì sao 72.485 sự kiện không làm tăng số giao dịch? Khi thiếu cột hoặc mã trùng khác nội dung cần xử lý thế nào? |
| Cung Gia Khánh | Slide 5, 8–9. Tại slide 11, mở EDA, giải thích phân phối và hạn 3 ngày. | Vì sao Mean cao hơn Median? P25/P75 nói gì? Spearman có chứng minh quan hệ nhân quả không? |
| Đỗ Duy Trường | Slide 6–7, 10–12. Điều phối demo KPI, replay, thiếu cột, tải ZIP và mở HTML/bảng KPI. | Vì sao dùng tỷ lệ của tổng? Các chiều đóng góp đối soát thế nào? Chính sách cần người nào duyệt và tiêu chí nào để mở rộng? |

Ba thành viên chuẩn bị và rà soát chéo. Dùng báo cáo Task 2, Task 3, Task 4 và hồ sơ Task 5 để mở bằng chứng đúng phần việc. Các ngưỡng thử chính sách là đề xuất, chưa phải kết quả thực nghiệm.

Trước buổi demo, điền URL đã triển khai ở bước riêng, kiểm tra mở từ phiên chưa đăng nhập và chạy thử bộ chuẩn. Khi luyện tập, dùng [hướng dẫn cục bộ](../../DEPLOY_GUIDE.md). Báo cáo HTML, các bảng và ảnh đều nằm trong ZIP của phiên chạy.
