# Deploy Next.js + FastAPI

Kiến trúc miễn phí phù hợp với dự án:

```text
Vercel (Next.js) -> Hugging Face Space (FastAPI) -> Supabase PostgreSQL
```

## 1. Deploy backend lên Hugging Face Spaces

1. Tạo Space mới tại <https://huggingface.co/new-space>.
2. Chọn **Docker**, quyền truy cập **Public**, gói **CPU Basic miễn phí**.
3. Đưa mã nguồn dự án lên Space. `Dockerfile` ở thư mục gốc sẽ chạy API tại cổng `7860`.
4. Vào **Settings → Variables and secrets**, thêm:

   - `DATABASE_URL`: chuỗi kết nối Supabase đã URL-encode mật khẩu.
   - `ADMIN_PASSWORD`: mật khẩu riêng cho trang quản trị luật.
   - `CORS_ORIGINS`: tạm đặt `http://localhost:3000`; thay bằng URL Vercel ở bước 3.

5. Khi build hoàn tất, kiểm tra:

```text
https://TEN-TAI-KHOAN-TEN-SPACE.hf.space/health
```

Kết quả hợp lệ là `{"status":"ok"}`.

## 2. Deploy frontend lên Vercel

1. Mở <https://vercel.com/new> và import repository GitHub.
2. Đặt **Root Directory** là `frontend`.
3. Framework Preset chọn **Next.js**.
4. Thêm biến môi trường:

```env
NEXT_PUBLIC_API_URL=https://TEN-TAI-KHOAN-TEN-SPACE.hf.space
```

5. Bấm **Deploy**.

## 3. Giới hạn CORS

Sau khi có URL Vercel, sửa secret `CORS_ORIGINS` của Hugging Face Space:

```env
CORS_ORIGINS=https://ten-du-an.vercel.app
```

Nếu có cả domain chính và preview, phân tách bằng dấu phẩy. Khởi động lại Space sau khi thay đổi.

## 4. Kiểm tra sau deploy

- Trang chủ mở được trên điện thoại và máy tính.
- Trang Tư vấn nhận đủ 14 điểm và trả đúng Top-3.
- Dashboard hiển thị metrics và ma trận nhầm lẫn.
- Trang Quản trị từ chối mật khẩu sai, cho phép CRUD luật với mật khẩu đúng.
- Tùy chọn lưu lịch sử chỉ hoạt động khi sinh viên đồng ý.
- Không có secret trong GitHub, log trình duyệt hoặc biến `NEXT_PUBLIC_*`.

## Lưu ý

- Hugging Face Space miễn phí có thể ngủ khi không sử dụng; lần gọi đầu tiên sẽ chậm hơn.
- `ADMIN_PASSWORD` và `DATABASE_URL` chỉ đặt ở backend. Tuyệt đối không đặt chúng trong Vercel với tiền tố `NEXT_PUBLIC_`.
- Khi mật khẩu Supabase chứa ký tự đặc biệt như `@`, `#`, `/`, phải URL-encode phần mật khẩu trong `DATABASE_URL`.
