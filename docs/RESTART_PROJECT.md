# Bật lại dự án sau thời gian không sử dụng

Thực hiện theo thứ tự `Supabase → Render → Vercel`.

## 1. Supabase

1. Mở [Supabase Dashboard](https://supabase.com/dashboard).
2. Chọn project hiện có; không tạo project mới nếu project chỉ đang `Paused`.
3. Chọn **Resume/Restore project** nếu có.
4. Đợi database hoạt động rồi kiểm tra hai bảng `rules` và `recommendations`.

Không chạy migration với `--replace` nếu chưa sao lưu.

## 2. Render

Mở <https://kbs-thuctap-api.onrender.com/health>. Gói miễn phí có thể cần thời gian khởi động; kết quả đúng là:

```json
{"status":"ok"}
```

Nếu lỗi kéo dài:

1. Mở [Render Dashboard](https://dashboard.render.com).
2. Chọn service `kbs-thuctap-api` và xem **Logs/Events**.
3. Dùng **Restart service** để chạy lại phiên bản hiện tại.
4. Chỉ dùng **Deploy latest commit** khi cần cập nhật code.

Với `psycopg.OperationalError`, kiểm tra Supabase đã resume, URI còn đúng và mật khẩu đã percent-encode.

## 3. Vercel

Mở <https://kbs-thuctap.vercel.app>. Vercel thường không cần bật lại thủ công.

Nếu giao diện mở nhưng không có dữ liệu:

1. Xác nhận backend `/health` đã `ok`.
2. Tải lại bằng `Ctrl+F5`.
3. Kiểm tra biến `NEXT_PUBLIC_API_URL`.
4. Chỉ redeploy khi biến môi trường hoặc code đã thay đổi.

## 4. Kiểm tra chức năng

```powershell
$backend = "https://kbs-thuctap-api.onrender.com"
$frontend = "https://kbs-thuctap.vercel.app"

Invoke-RestMethod "$backend/health"
$config = Invoke-RestMethod "$backend/api/config"
$config.courses.Count
$config.majors.Count
Invoke-WebRequest $frontend -UseBasicParsing
```

Kết quả mong đợi: health 200, 14 môn, 7 ngành và frontend 200. Sau đó thử tư vấn Top-3, Dashboard, đăng nhập Quản trị và lịch sử gần đây.

## 5. Docker Desktop

Không cần Docker Desktop để sử dụng production. Docker chỉ cần khi build hoặc smoke test backend local.

## Checklist

```text
[ ] Resume Supabase nếu bị pause
[ ] Mở Render /health và chờ status=ok
[ ] Mở Vercel và tải lại trang
[ ] Kiểm tra 14 môn, 7 ngành và Top-3
[ ] Kiểm tra Dashboard, Quản trị và lịch sử
```

Không deploy lại nếu nguyên nhân chỉ là dịch vụ miễn phí tạm ngủ.
