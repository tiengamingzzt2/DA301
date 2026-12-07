# Triển khai Web Agent Tươi Mỗi Ngày

**Bản đang hoạt động:** https://da301-tuoi-moi-ngay.onrender.com/ . Docker trên Render hiện phục vụ cả giao diện và Python cùng URL; Link `da301-three.vercel.app` đã kiểm tra chuyển từ trang chủ sang Render; URL Render là địa chỉ chính thức. Không dùng `da301-nbvt.vercel.app` vì còn bị Vercel Authentication bảo vệ. Đã kiểm thử HTTPS với bốn bước duyệt và gói 47 tệp. Xem [cấu hình triển khai hiện hành](DEPLOY_ONLINE.md) và [bằng chứng](outputs/logs/render_public_demo.json). Phần mô tả Vercel–Render bên dưới là phương án tách hai dịch vụ khi cần.

Web Agent gồm **Next.js App Router, Tailwind CSS và Recharts trên Vercel** cùng **FastAPI trên Render**. Điểm vào backend là `web_app/api/index.py`. API gọi bộ điều phối `agent_core/pipeline.py` dùng cùng bốn Skill Python như CLI. Phiên chạy nhận các sự kiện SSE theo từng Skill và Gate, rồi nhận các bảng và tệp vừa sinh để hiển thị hoặc tải xuống.

## 1. Vì sao dùng Render cho backend

Số đo cấu hình nền trước khi bổ sung thư viện Markdown cho báo cáo HTML, target **CPython 3.12, Linux x86_64**, cài binary wheel vào một thư mục trống với `--no-compile`. Bản sửa giữ phương án Render; cần đo lại kích thước chính xác nếu thay đổi nền tảng triển khai.

| Hạng mục | Kích thước chưa nén |
|---|---:|
| Phụ thuộc Python | 303.123.137 byte |
| Tổng cùng mã Python và bộ nguồn ZIP | Khoảng 304,6 MB |
| Ngưỡng thiết kế | 250 MB |

Gói vượt ngưỡng thiết kế 250 MB ngay cả trước khi cộng runtime. Repo có [Dockerfile](Dockerfile) và [render.yaml](render.yaml) để chạy backend. Frontend trên Vercel gọi thẳng API bằng `NEXT_PUBLIC_API_URL`. Giới hạn CSV do ứng dụng đặt là 4,2 MB. [Giới hạn Vercel Functions](https://vercel.com/docs/functions/limitations)

`web_app/assets/de07.zip` chứa đúng bộ nguồn giả lập và dùng làm đầu vào chỉ đọc. Mỗi yêu cầu giải nén vào thư mục tạm riêng, ghi kết quả qua staging và trả tệp nén qua SSE. Trình duyệt giữ kết quả của phiên hiện tại để xem và tải. Tải ZIP trước khi tải lại trang nếu cần giữ hồ sơ phiên.

## 2. Chạy toàn bộ ứng dụng trên máy cục bộ

Cài **Python 3.12**, **Node.js 22 trở lên** và **pnpm 10**. Từ thư mục gốc dự án, mở terminal thứ nhất để chạy FastAPI.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r web_app/requirements.txt
python -m uvicorn web_app.api.index:app --host 127.0.0.1 --port 8000
```

Mở terminal thứ hai để chạy Next.js. `NEXT_PUBLIC_API_URL` dùng URL gốc của backend, ví dụ `http://127.0.0.1:8000`.

```sh
cd web_app
cp .env.example .env.local
pnpm install --frozen-lockfile
pnpm dev
```

Mở [Web Agent cục bộ](http://localhost:3000) và [Swagger API](http://127.0.0.1:8000/api/docs). Tạo bản production bằng `pnpm build`, rồi xem bằng `pnpm start`. Nếu dùng cổng frontend khác 3000, thêm origin tương ứng vào `DA301_ALLOWED_ORIGINS` trước khi chạy Uvicorn.

Từ thư mục gốc, chạy bộ smoke test thông qua HTTP với backend đang mở.

```sh
python3 web_app/tests/smoke_api.py --url http://127.0.0.1:8000
```

Bộ test kiểm tra API health, danh mục nguồn, Swagger, CORS, chạy bộ chuẩn, thay nguồn A có thay đổi giá, upload replay, upload thiếu cột, hai ca kiểm thử trực tiếp và các phản hồi từ chối tệp. Bản chuẩn đi qua đủ 4 Skill và 4 Gate, trả 47 artefact cho bộ chuẩn, gồm 26 CSV và báo cáo điều hành sinh lại từ phiên chạy. [Log kiểm thử API và Chrome](outputs/logs/web_agent_smoke.log)

### Chạy cục bộ trên Windows

Từ thư mục gốc, tạo môi trường Python theo README, đặt `$env:PYTHONUTF8='1'` rồi chạy `.\.venv\Scripts\python.exe -m uvicorn web_app.api.index:app --host 127.0.0.1 --port 8000`. Ở terminal khác, vào `web_app`, đặt `$env:NEXT_PUBLIC_API_URL='http://127.0.0.1:8000'`, chạy `pnpm install --frozen-lockfile` và `pnpm dev`. Backend cho phép origin localhost:3000 mặc định.

### Nội dung gói tải của phiên chạy

Gói chuẩn có 47 tệp, gồm 26 CSV từ dữ liệu sạch/làm giàu đến EDA, KPI tháng–cửa hàng, đóng góp ba chiều, kiểm định và căn cứ hành động; báo cáo Task 2–4; báo cáo điều hành Markdown/HTML; sáu PNG; JSON kiểm toán; log và danh mục SHA-256. Replay bổ sung kết quả nạp lại và giao dịch mới. Giới hạn phản hồi tổng do ứng dụng đặt là 16 MB; frontend gọi thẳng Render để nhận SSE. Mỗi báo cáo điều hành được tính lại theo dữ liệu phiên, không sao chép báo cáo tĩnh có sẵn.

Sau giải nén ZIP, mở `reports/FINAL_EXECUTIVE_REPORT.html`. HTML chứa hình nhúng; các liên kết bảng cần giữ nguyên cây thư mục của ZIP. Trình duyệt giữ kết quả của phiên hiện tại, vì vậy tải gói trước khi tải lại trang. Web có bốn điểm duyệt bắt buộc sau các Skill; chỉ trả gói kết quả sau duyệt cuối. Đặt mốc KPI trước khi chạy và xem diễn giải từng KPI/biểu đồ. Việc áp dụng chính sách kinh doanh cần quản lý quyết định riêng.

## 3. Đưa mã nguồn lên GitHub

1. Tạo hoặc chọn repository GitHub cho dự án DA301.
2. Thêm vào cùng một repository các thư mục `web_app/`, `agent_core/`, `skills/`, tệp `tests/independent_kpi_audit.py`, `Dockerfile`, `render.yaml`, `.dockerignore` và tài liệu này. Giữ `web_app/pnpm-lock.yaml` và `web_app/assets/de07.zip` trong commit. Dockerfile cần truy cập các đường dẫn này từ thư mục gốc repository.
3. Commit và push nhánh muốn triển khai. Đặt thông tin môi trường trong dashboard của nhà cung cấp. `web_app/.env.example` cung cấp cấu hình mẫu cho máy cục bộ.

## 4. Tạo backend FastAPI trên Render

1. Trong Render, chọn **New → Blueprint** và kết nối repository GitHub. Chọn nhánh chứa `render.yaml` ở thư mục gốc.
2. Tạo dịch vụ theo Blueprint. Điền tạm `DA301_ALLOWED_ORIGINS=http://localhost:3000` nếu tên miền Vercel chưa có.
3. Xác nhận runtime **Docker**, Docker Context là `.` và Dockerfile Path là `./Dockerfile`. Blueprint đặt health check `/api/health`. Dockerfile khởi động Uvicorn trên `0.0.0.0` và đọc cổng từ `PORT`.
4. Chờ deploy thành công. Sao chép URL dịch vụ Render, ví dụ `https://da301-tuoi-moi-ngay-api.onrender.com`.
5. Mở `<URL_RENDER>/api/health`, kiểm tra HTTP 200 và `{"status":"ok","dataset":"De_07"}`. Dùng URL đó để thiết lập Vercel ở bước tiếp theo. [Blueprint Render](https://render.com/docs/blueprint-spec) · [Web Services trên Render](https://render.com/docs/web-services)

## 5. Tạo frontend trên Vercel

1. Trong Vercel, chọn **Add New → Project** và import cùng repository GitHub.
2. Chọn **Framework Preset = Next.js**, **Root Directory = web_app**, **Node.js = 24.x**. Giữ cơ chế phát hiện cài đặt tự động theo `pnpm-lock.yaml`. Build dùng `pnpm build`.
3. Thêm biến môi trường `NEXT_PUBLIC_API_URL=https://<tên-dịch-vụ>.onrender.com` vào môi trường Production và Preview nếu dùng preview. Điền URL gốc, bỏ phần `/api`.
4. Deploy và sao chép URL Vercel chính thức. File `web_app/.vercelignore` giữ thư mục API và ZIP nguồn ở phía backend. Khi đổi `NEXT_PUBLIC_API_URL`, tạo deployment frontend mới để Next.js biên dịch giá trị mới. [Monorepos trên Vercel](https://vercel.com/docs/monorepos) · [Package managers](https://vercel.com/docs/package-managers) · [Biến môi trường Next.js](https://nextjs.org/docs/pages/guides/environment-variables)
5. Vào **Render → Environment** và đặt `DA301_ALLOWED_ORIGINS=https://<tên-project>.vercel.app`. Có thể bổ sung các origin chính xác, phân cách bằng dấu phẩy. Mỗi origin chỉ gồm scheme và host, ví dụ `https://da301.example.com,http://localhost:3000`. Deploy lại backend khi đổi biến này.
6. Kiểm tra URL Vercel bằng cửa sổ ẩn danh. Nếu dự án bật Deployment Protection, cấp quyền truy cập cho người chấm hoặc chọn chính sách phù hợp cho URL demo.

## 6. Nghiệm thu trên URL

| Thao tác | Dấu hiệu đạt |
|---|---|
| Mở URL và chọn Bộ chuẩn Đề 07 | Nhãn **API sẵn sàng** xuất hiện. Khu kết quả chờ bạn chạy. |
| Bấm **Chạy Agent (4 Skills)** | Log tiến dần qua 4 Skill và 4 Gate. Đối soát **48.480 = 45.120 + 2.880 + 480** và sai lệch doanh thu bằng 0 VNĐ. |
| Chọn EDA & biểu đồ | Di chuột hoặc chạm vào biểu đồ để đọc số liệu và xem giao dịch ngoại lai. |
| Chọn KPI & chẩn đoán | So sánh Q3/Q4, xem đóng góp nhóm hàng/cửa hàng, rồi so sánh hai nhóm ngày còn hạn. |
| Chạy test replay và test thiếu cột | Replay lần hai có cùng 46.120 khóa. Ca thiếu cột dừng ở Gate 1 và các SHA-256 khớp. |
| Upload CSV | Chọn đúng chế độ **Thay source_A**, **Thay source_B** hoặc **Replay**. Với nguồn lịch sử, Gate 2 áp dụng quy mô De_07 là 24.000 / 24.480 dòng. Replay dùng các cột chuẩn và chạy trên bản sao trạng thái. |
| Tải kết quả | Tải CSV/Markdown/JSON riêng hoặc ZIP. ZIP giữ cấu trúc `data/`, `charts/`, `reports/`, `logs/`. Có download_manifest.json để kiểm tra SHA-256, báo cáo HTML có hình nhúng và toàn bộ 26 CSV phân tích. |

Có thể kiểm tra một lỗi lược đồ bằng tệp `missing.csv` chứa hai dòng sau. Chọn chế độ **Thay source_A.csv** và bấm chạy. Gate 1 phải dừng với thông báo thiếu cột.

```csv
record_id,record_date
TEST001,2025-01-01
```

## 7. Đọc lỗi triển khai

- **API chưa kết nối**. Kiểm tra URL qua `/api/health`, cấu hình origin trên Render và deployment mới nhất trên Vercel.
- **413**. Kiểm tra kích thước tệp CSV. Chọn bộ chuẩn để chạy trực tiếp từ ZIP đã đóng gói.
- **Gate 1 dừng**. Đọc danh sách cột hoặc lỗi cấu trúc trong log. Nguồn B dùng tên có tiền tố `src_`.
- **Gate 2 dừng**. Kiểm tra cả số dòng lẫn khóa nối. Với CSV thay nguồn lịch sử, giữ đúng số dòng của phần xuất tương ứng.
- **Agent đang xử lý một lượt khác**. Chờ lượt chạy hiện tại kết thúc rồi thử lại. Mỗi tiến trình backend chạy một pipeline tại một thời điểm để dùng an toàn các bước tạo biểu đồ.


## 8. Vận hành điểm duyệt

Chạy backend một process/worker: trạng thái chờ duyệt nằm trong RAM của process, tối đa 15 phút mỗi điểm. Một phiên chiếm worker xử lý kể cả khi chờ duyệt. Đóng tab/hủy yêu cầu sẽ hủy phiên; khởi động lại backend mất phiên đang chờ. Tải ZIP hoặc biên bản trước khi tải lại trang. Khi triển khai nhiều replica cần bổ sung kho phiên chung và hàng đợi; cấu hình hiện tại dành cho localhost hoặc một backend process. Backend phải cho phép kết nối SSE đủ lâu; đường truyền/proxy tự ngắt sẽ yêu cầu chạy lại. Không có API AI/LLM; diễn giải dựa trên bảng số liệu và quy tắc Python. Tên người duyệt chưa xác thực.
# Cập nhật cấu hình một dịch vụ

Dockerfile hiện build cả giao diện tĩnh và API Python trên cùng một URL. Xem [DEPLOY_ONLINE.md](DEPLOY_ONLINE.md) cho cách triển khai hiện hành và cấu hình Vercel ở thư mục gốc. Phần hướng dẫn tách Vercel/Render bên dưới vẫn áp dụng khi dùng hai dịch vụ.

