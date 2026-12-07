# DA301 Đề 07 · Tươi Mỗi Ngày

**Cấu trúc GitHub và triển khai:** xem [hướng dẫn online hiện hành](DEPLOY_ONLINE.md). Docker hiện chạy Web và API chung một dịch vụ; cấu hình Vercel ở thư mục gốc build giao diện từ `web_app`. Giữ nguyên các thư mục khi đẩy mã.

[Triển khai toàn bộ Web và máy chủ Python lên Render](https://render.com/deploy?repo=https%3A%2F%2Fgithub.com%2Ftiengamingzzt2%2FDA301). Cấu hình `render.yaml` dùng gói Free, chạy giao diện và API cùng URL, không yêu cầu người dùng đăng nhập. Chủ dự án cần đăng nhập Render để tạo dịch vụ lần đầu.

Data Analytics Agent phân tích hiệu quả bán hàng và rủi ro hạn sử dụng. Bài làm trả lời cửa hàng và nhóm hàng nào đóng góp vào biến động lợi nhuận gộp giữa Q3–Q4/2025 và giao dịch cận hạn có đặc điểm gì. Dữ liệu bán hàng trong đề là giả lập, đơn vị tiền là VNĐ. [Đề bài gốc](https://docs.google.com/document/d/1uqHFUOWb8hsozHm5QSb625zgVUrZbTrX/edit)

**URL Agent trực tuyến:** https://da301-tuoi-moi-ngay.onrender.com/ — Web và API cùng máy chủ, không cần đăng nhập hoặc key AI. Địa chỉ sử dụng và nộp bài là URL Render ở trên. Link `da301-three.vercel.app` đã kiểm thử chuyển sang Render từ trang chủ. Link `da301-nbvt.vercel.app` còn yêu cầu tài khoản Vercel, không dùng làm URL nộp. Bản sửa kết nối có thời gian chờ giới hạn và nút thử lại; bằng chứng tại `outputs/logs/connection_recovery.json`. Không phụ thuộc máy local hoặc tunnel.

**Rà soát mới nhất, 07/12/2026:** 40/40 test đạt. Phiên HTTPS công khai đã chạy đủ bốn bước duyệt, kiểm tra biểu đồ và sáu KPI, màn hình 390 px, tải 47 tệp và đối chiếu SHA-256. [Bằng chứng triển khai online](outputs/logs/render_public_demo.json). Các báo cáo và log trước đó được giữ nguyên theo từng lần kiểm thử.

**Trạng thái nghiệm thu:** Web Agent đã kiểm thử toàn luồng trên Render qua trình duyệt chưa đăng nhập. Biên bản phiên mẫu ghi rõ người duyệt là kiểm thử tự động, không thay thế duyệt chuyên môn của nhóm. Gói Free có thể cần khoảng một phút khởi động lại sau khi ngủ; phiên duyệt nằm trong RAM nên phải chạy lại nếu máy chủ khởi động lại. [Hướng dẫn triển khai](DEPLOY_ONLINE.md) · [Giới hạn gói Free](https://render.com/docs/free).

Mở [Thông tin truy cập và danh sách bàn giao](THONG_TIN_TRUY_CAP.md) để xem trạng thái URL và các tệp tương ứng với ba nhóm sản phẩm của đề.

## Demo trong ba bước

1. Mở URL Agent, xác nhận trạng thái **API sẵn sàng** và chọn **Bộ chuẩn Đề 07**. Có thể dùng **Tải lên CSV** để thử dữ liệu thay thế đúng schema hoặc thử ca thiếu cột.
2. Chọn mốc KPI và chiều đánh giá, sau đó bấm **Chạy Agent (4 Skills)**. Tại bốn điểm dừng, xem bằng chứng và nhập người duyệt để tiếp tục; chỉ sau duyệt cuối mới có kết quả mới. Tại **Chất lượng dữ liệu**, kiểm tra **48.480 = 45.120 sạch + 2.880 cách ly + 480 dư lặp**, giữ nguyên 45.120 dòng sau nối và chênh lệch doanh thu **0 VNĐ**.
3. Mở **EDA & biểu đồ** và **KPI & chẩn đoán**, di chuột lên biểu đồ để đọc số liệu rồi tải CSV, Markdown, JSON hoặc ZIP từ phiên chạy. Mở **Kiểm thử trực tiếp** để chạy replay hai lượt và thử thiếu `unit_price`.

## Nhóm thực hiện

| Thành viên | Phần việc chính | Bàn giao và demo |
|---|---|---|
| Nguyễn Bắc Việt Tiến | Dữ liệu | Chuẩn hóa, cách ly, khử lặp, nối bảng; giải thích dấu vết và đối soát Gate 1–2. |
| Cung Gia Khánh | EDA | Thống kê, biểu đồ, ngoại lai và giả thuyết; giải thích phạm vi và giới hạn suy luận. |
| Đỗ Duy Trường | KPI, chẩn đoán và tích hợp | Sáu KPI, phân rã, kiểm toán, kiểm thử, Web và gói tải; điều phối demo. |

## Kết quả của mỗi phiên chạy

Web tạo lại báo cáo điều hành từ số liệu của phiên, cung cấp **26 bảng CSV**, báo cáo Markdown/HTML, sáu biểu đồ, bằng chứng JSON, log và danh mục SHA-256 trong `download_manifest.json`. Gói chuẩn có **47 tệp**; chế độ replay có thêm bằng chứng và bảng giao dịch mới. ZIP giữ `data/`, `reports/`, `charts/`, `logs/`.

Sau giải nén, mở `reports/FINAL_EXECUTIVE_REPORT.html` để đọc hoặc in. Hình đã được nhúng trong HTML. Tải ZIP trước khi tải lại trang để lưu kết quả phiên. Web bắt buộc duyệt sau dữ liệu sạch, EDA, KPI và báo cáo dự thảo. Mỗi điểm hiển thị bằng chứng và chờ người duyệt; từ chối/yêu cầu sửa dừng phiên. Người dùng chọn mốc KPI trước khi chạy; từng biểu đồ và KPI có quan sát, ý nghĩa, đề xuất và giới hạn. Biên bản JSON ghi tên khai báo, thời gian, quyết định và SHA-256; chưa có xác thực tài khoản hoặc lưu lịch sử lâu dài trên máy chủ. [Hướng dẫn điểm duyệt và mốc KPI](outputs/reports/HUMAN_REVIEW_AND_KPI_GUIDE.md).

## Hồ sơ dành cho giảng viên

| Tài liệu | Mục đích |
|---|---|
| [Báo cáo điều hành Markdown](outputs/reports/FINAL_EXECUTIVE_REPORT.md) · [Bản HTML có thể in](outputs/reports/FINAL_EXECUTIVE_REPORT.html) | Hai câu hỏi điều hành, sáu KPI, ba phát hiện, hai hành động và phần việc của nhóm |
| [PowerPoint 12 slide theo mẫu Rikkei](outputs/reports/DA301_De07_Thuyet_trinh_Rikkei.pptx) · [Dàn ý thuyết trình](outputs/reports/PRESENTATION_SLIDES_OUTLINE.md) | Bộ trình chiếu có ghi chú, kịch bản demo và câu hỏi phản biện cho từng vai trò |
| [Hồ sơ kiểm thử Task 5](outputs/reports/Task5_Testing_and_Audit_Report.md) | Các ca kiểm thử, kiểm toán độc lập, lô replay, rollback, lỗi trước/sau và benchmark |
| [Hướng dẫn chạy và triển khai Web](DEPLOY_GUIDE.md) | Cài đặt FastAPI/Next.js, cấu hình Vercel–Render và kịch bản kiểm tra URL |

## Cây thư mục dự án

```text
file nộp giữa môn/
├── README.md
├── THONG_TIN_TRUY_CAP.md
├── DEPLOY_GUIDE.md
├── requirements.txt
├── Dockerfile
├── render.yaml
├── .dockerignore
├── Du_lieu/                         # bản sao nguồn đã đối chiếu SHA-256
│   └── De_07/                       # chỉ đọc, giữ nguyên dữ liệu gốc
├── rules/
│   └── agent_rules.md
├── agent_core/
│   ├── pipeline.py                  # điều phối 4 Skill và kiểm chứng
│   ├── reporting.py                 # báo cáo điều hành, HTML và căn cứ hành động theo lần chạy
│   ├── common.py                    # công thức, I/O và staging
│   └── plots.py
├── skills/
│   ├── source_schema.py
│   ├── 01_data_prep/                # SKILL.md, __main__.py, run_prep.py
│   ├── 02_eda/                      # SKILL.md, __main__.py, run_eda.py
│   ├── 03_kpi_engine/               # SKILL.md, __main__.py, run_kpi.py
│   └── 04_diagnostic_engine/        # SKILL.md, __main__.py, run_diagnostic.py
├── tests/
│   ├── requirements.txt
│   ├── verify_source.py
│   ├── test_initialization.py
│   ├── test_agent_pipeline.py
│   ├── independent_kpi_audit.py
│   ├── benchmark_pipeline.py
│   └── state_copy/replay/data/      # bản sao kiểm thử nạp lại
├── web_app/
│   ├── app/                         # trang chính, layout và CSS
│   ├── api/                         # FastAPI, xử lý phiên và kiểm thử trực tiếp
│   ├── components/                  # kết quả và biểu đồ tương tác
│   ├── lib/                         # SSE, định dạng và tải tệp
│   ├── assets/de07.zip              # bản nguồn đóng gói đã đối chiếu SHA-256
│   ├── tests/smoke_api.py
│   ├── package.json, pnpm-lock.yaml, requirements.txt, vercel.json
│   └── .env.example, .vercelignore, tsconfig.json, postcss.config.mjs, .gitignore
└── outputs/                         # kết quả tách khỏi nguồn
    ├── data/                        # clean, quarantine, duplicates, EDA, KPI, đối soát
    ├── charts/                      # phân phối, xu hướng, so sánh, tương quan và chẩn đoán
    ├── logs/                        # pipeline, pytest, trước/sau sửa lỗi và Web
    ├── reports/                     # hồ sơ Task 1–5, báo cáo điều hành, dàn ý và PowerPoint
    └── staging/                     # chạy thử và kiểm chứng trước khi công bố
```

Gói nộp có đủ 12 tệp tại `Du_lieu/De_07/`, khớp SHA-256 của bản đã dùng để phân tích. Pipeline đọc nguồn tại chỗ và ghi kết quả vào `outputs/` hoặc thư mục đầu ra do người chạy chỉ định. ZIP nguồn trong `web_app/assets/` dùng cho Web Agent triển khai. [Từ điển dữ liệu](Du_lieu/De_07/DATA_DICTIONARY.md) · [Ánh xạ cột](Du_lieu/De_07/schema_mapping.json) · [Dấu vết nguồn](outputs/data/task2_controls.json)

## Chạy lại pipeline và pytest

Chạy các lệnh dưới đây từ thư mục gốc dự án trên macOS/Linux với Python 3.12. Phiên bản khóa của Web và các yêu cầu kiểm thử nằm cùng mã nguồn.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r web_app/requirements.txt -r tests/requirements.txt

recheck_dir=$(mktemp -d)
python -m agent_core.pipeline --output-dir "$recheck_dir"
python -m pytest -v -s tests
```

- Lệnh pipeline chạy hết bốn Skill, kiểm toán KPI độc lập và công bố kết quả sau khi các Gate đạt. Lần chạy đánh giá trong ví dụ ghi vào `recheck_dir`, giữ hồ sơ nộp sẵn trong `outputs/`.
- Khi dữ liệu gốc nằm ở vị trí khác, thêm `--data-dir /duong-dan/den/Du_lieu/De_07` vào lệnh pipeline. Đặt `DA301_SOURCE_DIR` cho pytest nếu muốn bộ test dùng cùng thư mục nguồn đó.
- Bộ test có ca replay chạy trong `tests/state_copy/`. Lần nghiệm thu đã lưu **16 test đạt** và **18 phép đối soát KPI khớp**. [Log pytest](outputs/logs/pytest_evidence.log) · [Kiểm toán KPI](outputs/data/independent_kpi_audit.json) · [Log chạy lại từ gói nộp](outputs/logs/kiem_tra_goi_nop.log)
- Chạy giao diện cục bộ hoặc triển khai trực tuyến theo [hướng dẫn Web Agent](DEPLOY_GUIDE.md).

### Chạy trên Windows PowerShell

Sau khi cài Python 3.12, dùng lệnh sau từ thư mục gốc:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r web_app/requirements.txt -r tests/requirements.txt
$env:PYTHONUTF8 = "1"
.\.venv\Scripts\python.exe tests/verify_source.py
.\.venv\Scripts\python.exe -m agent_core.pipeline
.\.venv\Scripts\python.exe -m pytest -v -s tests
```

Khóa ghi hỗ trợ Windows và POSIX. Các lần kiểm tra bản sửa lưu trong [log pytest mới](outputs/logs/pytest_revision.log) và [biên bản kiểm thử bản sửa](outputs/reports/REVISION_VALIDATION.md); log cũ được giữ để đối chiếu lịch sử.

## Checklist đối chiếu Đề 07

Checklist đối chiếu toàn bộ nhóm yêu cầu, gồm cả mục cần hoàn thành trước khi nộp. **Đạt** chỉ đánh dấu kết quả có bằng chứng. [Đề bài gốc và yêu cầu sản phẩm nộp](https://docs.google.com/document/d/1uqHFUOWb8hsozHm5QSb625zgVUrZbTrX/edit)

| Mục | Yêu cầu chấm | Trạng thái và bằng chứng |
|---|---|---|
| Task 1 | Kiến trúc từ nhận dữ liệu đến báo cáo, đầu vào/ra, công cụ, điều kiện chạy tiếp và dừng cho người duyệt | **Đạt** · [Sơ đồ, tầng xử lý và bốn Gate](outputs/reports/Task1_Architecture_and_Skills.md) |
| Task 1 | Ít nhất bốn Skill với mục tiêu, input, output, cách gọi, điều kiện kiểm tra và tích hợp | **Đạt** · [Chuẩn bị](skills/01_data_prep/SKILL.md) · [EDA](skills/02_eda/SKILL.md) · [KPI](skills/03_kpi_engine/SKILL.md) · [Chẩn đoán](skills/04_diagnostic_engine/SKILL.md) · [Bộ điều phối](agent_core/pipeline.py) |
| Task 1 | Phân công theo thành viên thực tế, xác định sản phẩm bàn giao và cách ghép thành Agent | **Đã phân công ba thành viên** · [Phân công và tích hợp Git](outputs/reports/Task1_Architecture_and_Skills.md#4-phân-công-và-tích-hợp-git) · [Bảng phần việc trong báo cáo](outputs/reports/FINAL_EXECUTIVE_REPORT.md#phân-công-ba-thành-viên) |
| Task 2 | Đọc từ điển, ánh xạ và dùng đủ hai nguồn cùng các bảng liên quan, tính bằng công cụ trên toàn bộ 48.480 dòng | **Đạt** · [Bản đóng gói gồm nguồn, từ điển, ánh xạ và manifest](web_app/assets/de07.zip) · [Mã chuẩn bị](skills/01_data_prep/run_prep.py) · [Dấu vết nguồn](outputs/data/task2_controls.json) |
| Task 2 | Kiểu dữ liệu, khuyết, mã sai, lặp, ngoại lai và báo cáo chất lượng trước/sau | **Đạt** · [Bảng chất lượng đầu vào](outputs/data/quality_before.csv) · [Báo cáo Task 2](outputs/reports/Task2_Data_Quality_Report.md) |
| Task 2 | Bảng sạch, cách ly, bản dư, dấu vết nguồn và phép đối soát; giữ ngoại lai hợp lệ, cấm tự điền mã/ngày/giá | **Đạt** · [Bảng sạch](outputs/data/clean.csv) · [Cách ly](outputs/data/quarantine.csv) · [Bản dư](outputs/data/duplicates.csv) · [Ngoại lai giữ lại](outputs/data/valid_outliers.csv) · [Log chuẩn bị](outputs/logs/task2_prep.log) |
| Task 2 | Nối đúng khóa, một dòng sự kiện mỗi `record_id`, gộp tháng–đơn vị trước đối chiếu chỉ tiêu, kiểm tra số dòng và doanh thu | **Đạt** · [Sự kiện đã gộp](outputs/data/events_agg.csv) · [Giao dịch đã nối](outputs/data/enriched_transactions.csv) · [Đối chiếu tháng–cửa hàng](outputs/data/monthly_unit_vs_target.csv) · [Đối soát trước/sau](outputs/data/task2_controls.json) |
| Task 3 | `n`, mean, median, độ lệch chuẩn, min, max, P25 và P75 trên `COMPLETED`. Quy ước, đơn vị và diễn giải thực tế | **Đạt** · [Bảng mô tả](outputs/data/eda_summary_stats.csv) · [Báo cáo EDA](outputs/reports/Task3_EDA_Report.md) |
| Task 3 | Ít nhất bốn biểu đồ gồm phân phối, xu hướng tháng, so sánh nhóm, quan hệ hai biến | **Đạt** · [Phân phối](outputs/charts/01_revenue_distribution.png) · [Xu hướng tháng](outputs/charts/02_monthly_trend.png) · [So sánh nhóm](outputs/charts/03_group_comparison.png) · [Hạn dùng và giảm giá](outputs/charts/04_shelf_life_vs_discount.png) |
| Task 3 | Chọn và diễn giải tương quan, số cặp hợp lệ, giới hạn, kiểm hai ngoại lai và hình thành hai giả thuyết | **Đạt** · [Tương quan](outputs/data/eda_correlation.csv) · [Hai ca ngoại lai](outputs/data/eda_outlier_examples.csv) · [H1 và H2](outputs/data/eda_hypotheses.csv) |
| Task 4 | Năm KPI chung, KPI riêng, công thức, đơn vị, cấp dữ liệu, tử/mẫu, mẫu số bằng 0 và ý nghĩa | **Đạt** · [KPI theo kỳ](outputs/data/kpi_summary.csv) · [KPI theo tháng–cửa hàng](outputs/data/kpi_monthly_unit.csv) · [Đặc tả và diễn giải](outputs/reports/Task4_KPI_and_Diagnostic_Report.md) |
| Task 4 | So sánh Q3/Q4, phân rã theo ít nhất hai chiều và đối soát từng chiều | **Đạt** · [So sánh quý](outputs/data/quarter_comparison.csv) · [Nhóm hàng](outputs/data/gp_variance_by_category.csv) · [Cửa hàng/vùng](outputs/data/gp_variance_by_store_region.csv) · [Kênh](outputs/data/gp_variance_by_channel.csv) · [Kiểm tra tổng](outputs/data/diagnostic_controls.json) · [Cầu nối lợi nhuận gộp](outputs/charts/05_gp_waterfall_q3_q4.png) |
| Task 4 | Kiểm hai giả thuyết, so sánh nhóm ≤3/>3 ngày, giải thích giới hạn tồn kho và hàng hủy | **Đạt** · [Kết quả kiểm định](outputs/data/hypothesis_tests.csv) · [So sánh nhóm hạn](outputs/data/near_expiry_comparison.csv) · [Biểu đồ cận hạn](outputs/charts/06_near_expiry_comparison.png) · [Cơ cấu mặt hàng](outputs/data/near_expiry_product_mix.csv) · [Báo cáo và giới hạn](outputs/reports/Task4_KPI_and_Diagnostic_Report.md#giới-hạn-dữ-liệu) |
| Task 5 | Ít nhất tám test có đầu vào, kỳ vọng, kết quả, kết luận. Kiểm toán độc lập ít nhất ba KPI | **Đạt** · [Mã test](tests/test_agent_pipeline.py) · [Hồ sơ từng ca](outputs/reports/Task5_Testing_and_Audit_Report.md) · [Mã kiểm toán độc lập](tests/independent_kpi_audit.py) · [Đối soát KPI](outputs/data/independent_kpi_audit.json) |
| Task 5 | Replay hai lần, thiếu cột dừng và giữ kết quả cũ, lỗi trước/sau, thời gian hai lần chạy | **Đạt** · [Bản sao replay](tests/state_copy/replay/data/clean.csv) · [Log replay và SHA-256 rollback](outputs/logs/pytest_evidence.log) · [Lỗi trước khi sửa](outputs/logs/task5_audit_before_fix.log) · [Lần chạy hợp lệ](outputs/logs/pipeline_execution.log) · [Benchmark](outputs/data/benchmark.json) |
| Bàn giao | Mã nguồn, cấu hình, thư viện, hướng dẫn chạy và triển khai, nhật ký chạy. Nguồn giữ nguyên và kết quả lưu riêng | **Đạt trong hồ sơ** · [Quy tắc Agent](rules/agent_rules.md) · [Thư viện Python](requirements.txt) · [Thư viện Web](web_app/package.json) · [Cấu hình Vercel](web_app/vercel.json) · [Cấu hình Render](render.yaml) · [Nhật ký pipeline](outputs/logs/pipeline_execution.log) |
| Triển khai | Chọn/nhập dữ liệu, chạy Agent thực tế, xem/tải kết quả. Nếu tách dịch vụ, frontend và backend cùng hoạt động qua Internet | **Đạt cục bộ, chờ nghiệm thu trực tuyến** · [Mã giao diện](web_app/app/page.tsx) · [API chạy theo phiên](web_app/api/index.py) · [Smoke test](web_app/tests/smoke_api.py) · [Log kiểm tra](outputs/logs/web_agent_smoke.log) · [Quy trình nghiệm thu URL](DEPLOY_GUIDE.md#6-nghiệm-thu-trên-url) |
| Sản phẩm nộp | URL Agent đã triển khai, hướng dẫn truy cập và tài khoản thử nếu cần | **Chờ điền URL và kiểm tra truy cập** · Placeholder ở đầu README · [Hướng dẫn triển khai](DEPLOY_GUIDE.md) |
| Sản phẩm nộp | Ba insight có số liệu, giải thích chỉ số, hai hành động đủ đối tượng/cách làm/KPI/giới hạn, bảng phần việc | **Có báo cáo và phân công ba thành viên** · [Báo cáo điều hành](outputs/reports/FINAL_EXECUTIVE_REPORT.md) · [Số liệu theo đối tượng đề xuất](outputs/data/action_baselines.csv) |
| Sản phẩm nộp | Slide và demo qua URL, mỗi thành viên giải thích phần việc, chỉ số và phép kiểm tra của mình | **Có PowerPoint và kịch bản, chờ xác nhận URL** · [Tệp trình chiếu 12 slide](outputs/reports/DA301_De07_Thuyet_trinh_Rikkei.pptx) · [Dàn ý và phân vai phản biện](outputs/reports/PRESENTATION_SLIDES_OUTLINE.md) |
| Nộp hồ sơ | Nộp qua biểu mẫu của đề trước hạn 12h00 ngày 07/12/2026, giờ Việt Nam | **Chờ nhóm nộp** · [Mục Sản phẩm nộp trong đề bài](https://docs.google.com/document/d/1uqHFUOWb8hsozHm5QSb625zgVUrZbTrX/edit) |
