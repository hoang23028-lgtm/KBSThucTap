# Chuyển dữ liệu sang Supabase

## 1. Phạm vi

Supabase PostgreSQL lưu hai bảng:

- `rules`: bộ luật, trạng thái kích hoạt và chỉ số kiểm chứng.
- `recommendations`: lịch sử tư vấn, điểm đầu vào và Top-3 kết quả.

Production hiện dùng Supabase; dữ liệu đã xác nhận gồm 17 luật, 7 luật bật và 10 bản ghi lịch sử. Đây là trạng thái vận hành, không phải dữ liệu huấn luyện mô hình.

Dữ liệu huấn luyện CSV và model Random Forest vẫn nằm trong repository. Khi không có
`DATABASE_URL`, dự án tự dùng SQLite để chạy local và kiểm thử.

## 2. Tạo dự án

1. Tạo một project tại [Supabase](https://supabase.com/dashboard).
2. Mở **Connect** và chọn **Session pooler**.
3. Sao chép URI cổng `5432`.
4. Nếu mật khẩu chứa ký tự đặc biệt, percent-encode phần mật khẩu trong URI; ví dụ `@` thành `%40`.

Ví dụ cấu hình local bằng PowerShell:

```powershell
$env:DATABASE_URL = "postgresql://postgres.PROJECT_REF:PASSWORD@HOST.pooler.supabase.com:5432/postgres"
$env:ADMIN_PASSWORD = "your-strong-password"
```

Không ghi URI thật vào `.env.example`, source code hoặc GitHub.

## 3. Khởi tạo schema

Ứng dụng tự tạo bảng khi kết nối lần đầu. Có thể chủ động mở Supabase SQL Editor và chạy
`supabase/schema.sql`. Schema bật RLS và không cấp quyền cho `anon`/`authenticated`; ứng dụng truy cập
từ backend bằng URI bí mật.

## 4. Chuyển dữ liệu hiện tại

Kiểm tra kết nối và số lượng trước:

```powershell
python scripts/migrate_to_supabase.py
```

Nếu Supabase đang trống, thực hiện migrate:

```powershell
python scripts/migrate_to_supabase.py --apply
```

Chỉ khi chủ động xóa dữ liệu đang có trên Supabase và thay bằng SQLite local:

```powershell
python scripts/migrate_to_supabase.py --apply --replace
```

Script giữ ID cũ, đồng bộ identity sequence và chuyển các trường JSON sang `JSONB`. Tùy chọn `--replace` xóa dữ liệu đích trước khi chép nên chỉ dùng sau khi đã sao lưu.

## 5. Cấu hình backend

Đặt `DATABASE_URL` và `ADMIN_PASSWORD` trong **Environment** của Render hoặc
biến môi trường khi chạy FastAPI local. Không đưa hai giá trị này sang frontend.

## 6. Kiểm tra

1. Trang quản trị hiển thị 17 luật và 7 luật đang bật.
2. Thêm một lịch sử tư vấn rồi kiểm tra bảng `recommendations` trên Supabase.
3. Reboot ứng dụng và xác nhận dữ liệu vẫn còn.
4. Chạy `python scripts/calibrate_rules.py` và kiểm tra đủ 17 luật, trong đó 7 luật đạt cổng chất lượng.

## 7. Quay lại SQLite

Xóa biến hoặc secret `DATABASE_URL`, sau đó khởi động lại ứng dụng. Dự án sẽ dùng lại `data/rules/rules.db` và tự tạo `data/history/recommendations.db` nếu chưa có; dữ liệu trên Supabase không bị xóa.
