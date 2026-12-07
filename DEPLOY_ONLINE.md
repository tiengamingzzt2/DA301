# Triển khai online — cấu trúc đã sắp xếp lại

Mã chạy nằm trong các thư mục được giữ nguyên cấu trúc. Không kéo từng tệp con ra thư mục gốc khi tải lên GitHub.

```text
Dockerfile                 # Build UI và Python trong cùng một dịch vụ
render.yaml                # Cấu hình Render Docker, một process
vercel.json                # Cấu hình Vercel khi Root Directory là thư mục gốc
web_app/
  package.json
  pnpm-lock.yaml
  next.config.mjs
  app/                     # Trang Web
  components/
  lib/
  api/                     # FastAPI, không phải API giả lập
  assets/de07.zip          # Nguồn gốc đóng gói
agent_core/                # Điều phối và báo cáo
skills/                    # Bốn Skills
Du_lieu/De_07/             # Dữ liệu gốc giữ nguyên
outputs/                   # Kết quả và bằng chứng riêng
tests/                     # Kiểm thử và kiểm toán độc lập
```

## Cách A — một dịch vụ Render, một URL cho toàn bộ Agent

Kết nối repository GitHub, chọn nhánh chứa cấu trúc này, tạo Web Service bằng Docker với Docker Context `.` và Dockerfile `./Dockerfile`. Có thể dùng Blueprint `render.yaml`. Health check là `/api/health`.

Docker có hai giai đoạn: Node 24 build Next.js thành các tệp tĩnh; Python 3.12 phục vụ cả Web và FastAPI. `DA301_STATIC_EXPORT=1` buộc UI gọi API trên cùng URL. `DA301_STATIC_DIR` trong Docker trỏ tới bản UI đã build. Không cần dịch vụ Node hoặc tên miền API thứ hai.

Chỉ chạy một process Uvicorn vì phiên chờ duyệt nằm trong RAM. Mỗi điểm chờ tối đa 15 phút. Sau khi Render báo Live, kiểm tra trang chủ, `/api/health`, chạy bộ chuẩn, duyệt đủ bốn bước và tải ZIP.

URL công khai chỉ được điền vào hồ sơ sau khi triển khai thành công và kiểm thử thực tế. Hiện chưa có xác nhận URL Render hoạt động.

## Cách B — Vercel cho giao diện, máy chủ Python riêng

Với cấu hình `vercel.json` ở gốc repository, đặt **Root Directory = `.`**. Vercel chạy cài đặt và build trong `web_app`, rồi phục vụ `web_app/out`. Cấu hình này sửa trường hợp Vercel phục vụ thư mục gốc không có trang index, dẫn đến 404.

Trước khi build, đặt `NEXT_PUBLIC_API_URL` thành URL HTTPS của backend Python đã hoạt động, ví dụ URL dịch vụ Render. Phải deploy lại frontend sau khi đổi biến môi trường. Nếu chưa có backend, giao diện có thể mở nhưng sẽ báo API chưa kết nối và chưa chạy được phân tích.

Nếu giữ cách triển khai Next.js trực tiếp từ **Root Directory = `web_app`**, dùng `web_app/vercel.json` với framework Next.js và không bật biến xuất tĩnh; lúc này bỏ các override build/output từ cách Root Directory gốc. Không trộn hai cấu hình thư mục.

Trên backend tách riêng, đặt `DA301_ALLOWED_ORIGINS` bằng origin Vercel chính xác. Không dùng `127.0.0.1` hoặc `localhost` làm API URL cho bản online.

## Xác minh và dữ liệu

Bản chạy chung một dịch vụ được kiểm tra cục bộ ở `http://127.0.0.1:8001/`. Đây là địa chỉ kiểm thử, không thay thế URL công khai. Thư viện Python đã được xác minh có wheel Linux CPython 3.12 phù hợp Debian Bookworm. Dữ liệu nguồn được đối chiếu SHA-256; không đưa `.env.local`, `node_modules`, `.next`, bản export build hoặc bộ nhớ đệm Python lên GitHub.

Các log kiểm thử của lần triển khai nằm trong `outputs/logs/build_single_service.log`, `build_deploy_local.log` và `browser_single_service.log`.
