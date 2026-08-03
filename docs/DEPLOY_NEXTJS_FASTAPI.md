# Deploy Next.js + FastAPI

Kiến trúc production:

```text
Vercel (Next.js) → Render (FastAPI) → Supabase PostgreSQL
```

## Backend trên Render

1. Tạo **Web Service** từ repository GitHub.
2. Chọn runtime **Docker**, nhánh `master`, Dockerfile ở thư mục gốc.
3. Cấu hình Health Check Path là `/health`.
4. Thêm biến môi trường:

```env
DATABASE_URL=postgresql://...
ADMIN_PASSWORD=mat-khau-rieng
CORS_ORIGINS=https://kbs-thuctap.vercel.app
```

5. Deploy và kiểm tra `https://kbs-thuctap-api.onrender.com/health` trả về
   `{"status":"ok"}`.

Nên bật **Auto-Deploy: On Commit**. Khi Render chưa nhận commit mới, vào **Manual Deploy → Deploy latest commit** và xem tab **Logs** cho đến khi service ở trạng thái `Live`.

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
- Header CORS của `/health` phải trả đúng `https://kbs-thuctap.vercel.app`, không phải `*`.

Kiểm tra nhanh:

```powershell
Invoke-RestMethod https://kbs-thuctap-api.onrender.com/health
Invoke-RestMethod https://kbs-thuctap-api.onrender.com/api/config
Invoke-WebRequest https://kbs-thuctap.vercel.app -UseBasicParsing
```

Dockerfile hiện tại đã được build và smoke test thành công: health `200`, 14 môn, 7 ngành, Top-3 đủ ba kết quả và luật kích hoạt có metadata validation.

Render gói miễn phí có thể ngủ khi không có truy cập; lần gọi đầu tiên sau khi ngủ thường chậm hơn. Supabase Free có thể tạm dừng project không hoạt động; khi đó mở dashboard Supabase và chọn **Restore/Resume project** trước khi khởi động lại backend.
