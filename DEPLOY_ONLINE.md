# Triển khai online — cấu trúc đã sắp xếp lại

**URL chính thức:** https://da301-nbvt.vercel.app/ . Giao diện chạy trực tiếp trên Vercel, không đổi URL khi phân tích. Python chạy ở https://da301-tuoi-moi-ngay.onrender.com/ . Không cần đăng nhập hoặc key AI. Bằng chứng kiểm thử tại `outputs/logs/vercel_exact_domain.json`.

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

1. Mở [trang triển khai đã chọn đúng repository DA301](https://render.com/deploy?repo=https%3A%2F%2Fgithub.com%2Ftiengamingzzt2%2FDA301).
2. Chủ dự án đăng nhập Render, cho phép truy cập repository nếu được yêu cầu, rồi xem Blueprint từ `render.yaml`. Kiểm tra dịch vụ Docker và gói **Free** trước khi triển khai.
3. Khi dịch vụ báo Live, mở URL Render được cấp. URL này phục vụ cả giao diện và xử lý Python, không cần key OpenAI/Gemini và không cần nối thêm API khác.
4. Chạy bộ chuẩn, duyệt đủ bốn điểm, tải ZIP và kiểm tra báo cáo. Chỉ sau bước này mới ghi URL vào hồ sơ nộp.

Đăng nhập ở bước 2 dành cho chủ dự án quản lý hosting; người sử dụng Agent không phải đăng nhập. Gói Free có thể ngủ sau 15 phút không có yêu cầu và cần khoảng một phút khởi động lại: [giới hạn gói Free của Render](https://render.com/docs/free). Phiên đang duyệt nằm trong RAM, nên nếu máy chủ khởi động lại phải chạy lại phiên; tải kết quả về máy sau khi hoàn tất.

Kết nối repository GitHub, chọn nhánh chứa cấu trúc này, tạo Web Service bằng Docker với Docker Context `.` và Dockerfile `./Dockerfile`. Có thể dùng Blueprint `render.yaml`. Health check là `/api/health`.

Docker có hai giai đoạn: Node 24 build Next.js thành các tệp tĩnh; Python 3.12 phục vụ cả Web và FastAPI. `DA301_STATIC_EXPORT=1` buộc UI gọi API trên cùng URL. `DA301_STATIC_DIR` trong Docker trỏ tới bản UI đã build. Không cần dịch vụ Node hoặc tên miền API thứ hai.

Chỉ chạy một process Uvicorn vì phiên chờ duyệt nằm trong RAM. Mỗi điểm chờ tối đa 15 phút. Sau khi Render báo Live, kiểm tra trang chủ, `/api/health`, chạy bộ chuẩn, duyệt đủ bốn bước và tải ZIP.

URL Render nêu trên đã được triển khai và kiểm thử thực tế. Phiên duyệt trong bằng chứng là kiểm thử tự động, không phải phê duyệt chuyên môn của nhóm.

## Cách B — cấu hình đang dùng: Vercel cho giao diện, Render cho Python

1. Dự án Vercel `da301` dùng repository `tiengamingzzt2/DA301`, nhánh `main`. Với `vercel.json` ở gốc, đặt Root Directory là `.`; build trong `web_app` và phục vụ `web_app/out`.
2. Trong Vercel Project → Domains, `da301-nbvt.vercel.app` phải là domain của dự án ở Production, không chỉ là alias tự sinh. Domain đã được gắn và xác minh; không cần tắt bảo vệ của các URL Preview khác.
3. `web_app/next.config.mjs` nhận biết `VERCEL=1` và build giao diện với `NEXT_PUBLIC_API_URL=https://da301-tuoi-moi-ngay.onrender.com`. Cấu hình này tránh dùng nhầm localhost hoặc tunnel cũ. Không có chuyển hướng giao diện sang Render.
4. Docker đặt `DA301_ALLOWED_ORIGINS=https://da301-nbvt.vercel.app,https://da301-three.vercel.app`. Đây là danh sách chính xác để trình duyệt gọi dữ liệu, chạy SSE và gửi quyết định duyệt JSON. Các origin khác không được cấp CORS.
5. Nếu sửa API/Docker, cần deploy lại Render. Dịch vụ tạo từ URL Git công khai hiện dùng Manual Deploy → Deploy latest commit. Nếu sửa giao diện, GitHub sẽ kích hoạt bản build Vercel mới; đợi Ready trước khi kiểm thử.
6. Kiểm thử bằng trình duyệt chưa đăng nhập: URL giữ nguyên Vercel, API sẵn sàng, chạy bộ chuẩn, duyệt đủ bốn giai đoạn, tải ZIP và xác minh danh mục SHA-256.

Nếu dùng Root Directory `web_app`, dùng `web_app/vercel.json` và framework Next.js. Không trộn các override install/build/output của cấu hình gốc. Cả hai cấu hình hiện không có `redirects`.

Docker vẫn build giao diện dự phòng trên Render bằng `DA301_STATIC_EXPORT=1`, ép API cùng origin. URL nộp bài và sử dụng chính là URL Vercel ở trên.

## Xác minh và dữ liệu

Bản chạy chung một dịch vụ được kiểm tra cục bộ ở `http://127.0.0.1:8001/`. Đây là địa chỉ kiểm thử, không thay thế URL công khai. Thư viện Python đã được xác minh có wheel Linux CPython 3.12 phù hợp Debian Bookworm. Dữ liệu nguồn được đối chiếu SHA-256; không đưa `.env.local`, `node_modules`, `.next`, bản export build hoặc bộ nhớ đệm Python lên GitHub.

Các log kiểm thử của lần triển khai nằm trong `outputs/logs/build_single_service.log`, `build_deploy_local.log` và `browser_single_service.log`.
