# Deploy Next.js + FastAPI

Kiến trúc production:

```text
Vercel (Next.js) → Render (FastAPI) → Supabase PostgreSQL
```

## Backend trên Render

1. Tạo **Web Service** từ repository GitHub.
2. Chọn runtime **Docker** và nhánh `master`.
3. Cấu hình Health Check Path là `/health`.
4. Thêm biến môi trường:

```env
DATABASE_URL=postgresql://...
ADMIN_PASSWORD=mat-khau-rieng
CORS_ORIGINS=https://kbs-thuctap.vercel.app
```

5. Deploy và kiểm tra `https://kbs-thuctap-api.onrender.com/health` trả về
   `{"status":"ok"}`.

Khi Render không tự nhận commit, vào **Manual Deploy → Deploy latest commit**.

## Frontend trên Vercel

1. Import repository và đặt Root Directory là `frontend`.
2. Thêm biến production:

```env
NEXT_PUBLIC_API_URL=https://kbs-thuctap-api.onrender.com
```

3. Deploy và truy cập `https://kbs-thuctap.vercel.app`.

## Kiểm tra sau deploy

- Trang Tư vấn nhận đủ 14 điểm và trả Top-3.
- Dashboard hiển thị dữ liệu, metrics và ma trận nhầm lẫn.
- Trang Quản trị xác thực đúng, hiển thị 17 luật và bốn chỉ số validation.
- Chỉ luật `quality_passed=true` được phép bật.
- Lịch sử chỉ được ghi khi người dùng chọn lưu.
- Không đặt `DATABASE_URL` hoặc `ADMIN_PASSWORD` trong biến `NEXT_PUBLIC_*`.

Render gói miễn phí có thể ngủ khi không có truy cập; lần gọi đầu tiên thường chậm hơn.
