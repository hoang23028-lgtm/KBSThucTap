# Deploy Next.js + FastAPI

Kiến trúc production:

```text
Vercel (Next.js) → Render (FastAPI/Docker) → Supabase PostgreSQL
```

## Backend trên Render

1. Tạo Web Service từ repository GitHub, nhánh `master`.
2. Chọn runtime Docker và dùng `Dockerfile` ở thư mục gốc.
3. Đặt Health Check Path là `/health`.
4. Khai báo biến môi trường:

```env
DATABASE_URL=postgresql://...
ADMIN_PASSWORD=use-a-strong-secret
CORS_ORIGINS=https://kbs-thuctap.vercel.app
```

Render cấp biến `PORT`; Dockerfile đã chạy Uvicorn theo biến này. Không đưa secret vào Dockerfile hoặc repository.

Kiểm tra sau deploy:

```powershell
Invoke-RestMethod https://kbs-thuctap-api.onrender.com/health
Invoke-RestMethod https://kbs-thuctap-api.onrender.com/api/config
```

## Frontend trên Vercel

1. Import cùng repository.
2. Đặt Root Directory là `frontend`.
3. Khai báo biến Production:

```env
NEXT_PUBLIC_API_URL=https://kbs-thuctap-api.onrender.com
```

4. Deploy và mở <https://kbs-thuctap.vercel.app>.

`DATABASE_URL` và `ADMIN_PASSWORD` tuyệt đối không được đặt trong biến `NEXT_PUBLIC_*`.

## Checklist sau deploy

- `/health` trả HTTP 200 và `{"status":"ok"}`.
- `/api/config` trả đúng 14 môn, 7 ngành và trọng số AI/chuyên gia 0,4/0,6.
- Trang Tư vấn trả đủ ba kết quả.
- Dashboard tải được thống kê và metrics từ artifact.
- Trang Quản trị đăng nhập được; bộ luật chuẩn có 17 luật, 7 luật đạt cổng.
- Lịch sử chỉ tăng khi người dùng chọn lưu.
- CORS chỉ cho phép origin frontend đã cấu hình, không dùng `*`.

## Cập nhật phiên bản

- Render: **Manual Deploy → Deploy latest commit** nếu Auto-Deploy chưa chạy.
- Vercel: redeploy deployment production khi code hoặc biến môi trường thay đổi.
- Không redeploy chỉ vì dịch vụ miễn phí đang ngủ; hãy đánh thức/khôi phục theo [RESTART_PROJECT.md](RESTART_PROJECT.md).

## Trạng thái đã kiểm tra

Trong lần rà soát gần nhất, frontend trả HTTP 200; backend health trả `ok`; config trả 14 môn, 7 ngành và tỷ lệ 40% AI/60% chuyên gia. Trạng thái này có thể thay đổi theo dịch vụ, vì vậy luôn dùng các lệnh kiểm tra ở trên khi vận hành.
