# Bật lại dự án sau thời gian không sử dụng

Dự án production gồm ba dịch vụ:

```text
Vercel (Next.js) → Render (FastAPI) → Supabase PostgreSQL
```

Thực hiện theo thứ tự **Supabase → Render → Vercel** để backend không khởi động khi database còn tạm dừng.

## 1. Khôi phục Supabase

1. Truy cập [Supabase Dashboard](https://supabase.com/dashboard).
2. Chọn project của dự án.
3. Nếu project có trạng thái `Paused`, chọn **Resume project** và xác nhận.
4. Chờ project hoạt động trở lại.
5. Mở **Table Editor**, kiểm tra hai bảng:
   - `rules`: 17 luật, trong đó 7 luật đang bật sau hiệu chỉnh.
   - `recommendations`: lịch sử tư vấn đã lưu.

Không tạo project mới nếu project cũ chỉ đang tạm dừng. Không chạy migration với `--replace` khi chưa sao lưu vì tùy chọn này xóa dữ liệu đích trước khi chép.

## 2. Đánh thức backend Render

Mở địa chỉ:

<https://kbs-thuctap-api.onrender.com/health>

Backend Render Free có thể cần khoảng một phút để khởi động lại. Khi thành công, API trả:

```json
{"status":"ok"}
```

Nếu chờ quá 2–3 phút mà API vẫn lỗi:

1. Truy cập [Render Dashboard](https://dashboard.render.com).
2. Chọn service `kbs-thuctap-api`.
3. Mở **Events** hoặc **Logs** để xem lỗi gần nhất.
4. Chọn **Manual Deploy → Restart service** để chạy lại đúng phiên bản đang triển khai.
5. Chỉ chọn **Deploy latest commit** khi cần đưa code mới từ GitHub lên.

Nếu log có `psycopg.OperationalError`, kiểm tra:

- Supabase đã resume hoàn toàn chưa.
- `DATABASE_URL` trong Render Environment có đúng không.
- Mật khẩu database có vừa được đổi không.
- Ký tự đặc biệt trong mật khẩu đã được percent-encode trong URI chưa, ví dụ `@` thành `%40`.

## 3. Kiểm tra frontend Vercel

Mở:

<https://kbs-thuctap.vercel.app>

Vercel thường không cần bật lại thủ công. Nếu giao diện mở được nhưng không có dữ liệu:

1. Kiểm tra endpoint `/health` của Render đã trả `ok`.
2. Chờ Supabase và Render khởi động hoàn toàn.
3. Tải lại trang bằng `Ctrl + F5`.
4. Nếu vẫn lỗi, vào Vercel → project `kbs-thuctap` → **Deployments** → deployment production gần nhất → **Redeploy**.

Biến môi trường production của frontend phải là:

```env
NEXT_PUBLIC_API_URL=https://kbs-thuctap-api.onrender.com
```

Không đặt `DATABASE_URL` hoặc `ADMIN_PASSWORD` trong biến `NEXT_PUBLIC_*`.

## 4. Kiểm tra chức năng

Sau khi ba dịch vụ hoạt động, kiểm tra:

1. Trang chủ, Tư vấn, Dashboard và Quản trị đều mở được.
2. Trang Tư vấn hiển thị đủ 14 môn và trả về đúng ba chuyên ngành.
3. Dashboard hiển thị dữ liệu của 895 sinh viên và metrics mô hình.
4. Đăng nhập Quản trị và kiểm tra đủ 17 luật, trong đó 7 luật đang bật.
5. Lịch sử gần đây hiển thị các bản ghi đã lưu.

Kiểm tra nhanh bằng PowerShell:

```powershell
$frontend = "https://kbs-thuctap.vercel.app"
$backend = "https://kbs-thuctap-api.onrender.com"

Invoke-RestMethod "$backend/health"
Invoke-RestMethod "$backend/api/config"
Invoke-WebRequest $frontend -UseBasicParsing
```

Kết quả mong đợi:

- Frontend: HTTP `200`.
- Backend health: HTTP `200`, `status=ok`.
- Config: 14 môn và 7 chuyên ngành.
- CORS: cho phép `https://kbs-thuctap.vercel.app`, không dùng `*`.

## 5. Khi nào cần Docker Desktop?

Không cần bật Docker Desktop để sử dụng website production. Docker chỉ cần khi build hoặc kiểm thử backend trên máy cá nhân:

```powershell
docker build -t kbs-thuctap-api .
docker run --rm -p 7860:7860 `
  -e ADMIN_PASSWORD="your-password" `
  -e CORS_ORIGINS="http://localhost:3000" `
  kbs-thuctap-api
```

Sau đó kiểm tra `http://localhost:7860/health`.

## 6. Checklist ngắn

```text
[ ] Resume Supabase nếu project bị pause
[ ] Mở Render /health và chờ status=ok
[ ] Mở website Vercel, tải lại bằng Ctrl+F5
[ ] Thử một lượt tư vấn Top-3
[ ] Kiểm tra Dashboard, lịch sử và 17 luật
```

Không cần deploy lại nếu chỉ do dịch vụ tạm ngủ. Chỉ redeploy khi code, biến môi trường hoặc cấu hình triển khai đã thay đổi.
