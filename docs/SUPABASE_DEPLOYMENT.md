# Cấu hình Supabase PostgreSQL

## Phạm vi lưu trữ

Supabase chỉ lưu dữ liệu vận hành:

- `rules`: điều kiện, trọng số, trạng thái và metrics kiểm định luật.
- `recommendations`: lịch sử tư vấn khi người dùng chủ động chọn lưu.

CSV huấn luyện và artifact Random Forest vẫn nằm trong repository; Supabase không tham gia huấn luyện model.

## Tạo kết nối

1. Tạo hoặc mở project tại [Supabase Dashboard](https://supabase.com/dashboard).
2. Mở **Connect**, chọn URI pooler tương thích với môi trường Render.
3. Percent-encode mật khẩu trong URI, ví dụ `@` thành `%40`.
4. Đặt URI vào `DATABASE_URL` của backend.

```powershell
$env:DATABASE_URL = "postgresql://postgres.PROJECT_REF:PASSWORD@HOST.pooler.supabase.com:5432/postgres"
$env:ADMIN_PASSWORD = "use-a-strong-secret"
```

Không ghi URI thật vào `.env.example`, ảnh chụp, tài liệu hoặc GitHub.

## Schema và quyền truy cập

Ứng dụng tự tạo/migrate schema khi backend kết nối lần đầu. Có thể chạy thủ công `supabase/schema.sql` trong SQL Editor.

Schema bật RLS và thu hồi quyền bảng của `anon`/`authenticated`. Backend truy cập bằng `DATABASE_URL`; frontend không kết nối trực tiếp database.

## Migration từ SQLite

Dry-run trước:

```powershell
python scripts/migrate_to_supabase.py
```

Chép dữ liệu:

```powershell
python scripts/migrate_to_supabase.py --apply
```

Chỉ dùng lệnh sau khi chủ động xóa dữ liệu đích và đã sao lưu:

```powershell
python scripts/migrate_to_supabase.py --apply --replace
```

`--replace` xóa dữ liệu hai bảng đích trước khi chép. Script giữ ID, đồng bộ identity sequence và chuyển trường JSON sang `JSONB`.

## Hiệu chỉnh luật sau migration

Bộ luật chuẩn của repository có 17 luật; database local đã hiệu chỉnh có 7 luật đạt cổng và đang bật. Sau khi tạo lại hoặc thay thế bảng luật:

```powershell
python scripts/calibrate_rules.py
python scripts/calibrate_rules.py --apply
```

Lệnh `--apply` ghi vào database đang được `DATABASE_URL` trỏ tới. Không chạy trên production nếu chưa kiểm tra kết quả dry-run và sao lưu.

## Kiểm tra

1. Backend `/health` trả `ok`.
2. Trang Quản trị có đủ 17 luật và 7 luật đạt cổng.
3. Tạo một tư vấn có chọn lưu, sau đó kiểm tra `recommendations`.
4. Khởi động lại backend và xác nhận dữ liệu vẫn còn.

Số bản ghi lịch sử là dữ liệu vận hành và thay đổi theo sử dụng; không dùng con số này làm điều kiện kỹ thuật cố định.

## Quay lại SQLite

Xóa biến `DATABASE_URL` rồi khởi động lại backend. Ứng dụng dùng `data/rules/rules.db` và tự tạo `data/history/recommendations.db` nếu cần; dữ liệu Supabase không bị xóa.
