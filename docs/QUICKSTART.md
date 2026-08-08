# Chạy dự án local

## Yêu cầu

- Python 3.11; artifact hiện được tạo bằng scikit-learn 1.5.2.
- Node.js 20 trở lên.
- Không cần Docker hoặc Supabase khi chạy local.

## Backend

Từ thư mục gốc:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:ADMIN_PASSWORD = "change-this-password"
$env:CORS_ORIGINS = "http://localhost:3000"
python -m uvicorn backend.main:app --reload --port 8000
```

Kiểm tra:

```powershell
Invoke-RestMethod http://localhost:8000/health
Invoke-RestMethod http://localhost:8000/api/config
```

Backend không tự đọc file `.env`; cần export biến trong terminal hoặc dùng cơ chế nạp biến của IDE. Nếu không có `DATABASE_URL`, ứng dụng dùng SQLite local.

## Frontend

Mở terminal thứ hai:

```powershell
Set-Location frontend
Copy-Item .env.example .env.local
npm ci
npm run dev
```

Mở <http://localhost:3000>. File `frontend/.env.local` chỉ cần:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Dùng Supabase từ local

Chỉ thêm biến sau khi đã có URI pooler hợp lệ:

```powershell
$env:DATABASE_URL = "postgresql://postgres.PROJECT_REF:PASSWORD@HOST.pooler.supabase.com:5432/postgres"
```

Mật khẩu trong URI phải được percent-encode, ví dụ `@` thành `%40`. Không đưa URI thật vào Git.

## Lệnh bảo trì

| Lệnh | Tác động |
|---|---|
| `python scripts/verify_offline.py` | Tái tạo báo cáo kiểm chứng; không sửa model/database |
| `python scripts/compare_models.py` | So sánh Logistic Regression và XGBoost |
| `python scripts/evaluate_hybrid_weights.py` | So sánh tỷ lệ AI/chuyên gia |
| `python scripts/calibrate_rules.py` | Chỉ in chất lượng luật |
| `python scripts/calibrate_rules.py --apply` | Ghi metrics, trọng số và trạng thái luật vào database đang kết nối |
| `python scripts/train.py` | Huấn luyện lại và ghi đè `models/random_forest.joblib` |
| `python scripts/migrate_to_supabase.py` | Dry-run migration |
| `python scripts/migrate_to_supabase.py --apply` | Chép SQLite lên Supabase |

Sau khi tạo mới hoặc thay thế database luật, phải chạy `calibrate_rules.py --apply` trước khi dùng hệ chuyên gia.

## Docker backend

```powershell
docker build -t kbs-thuctap-api .
docker run --rm -p 7860:7860 `
  -e ADMIN_PASSWORD="change-this-password" `
  -e CORS_ORIGINS="http://localhost:3000" `
  kbs-thuctap-api
```

Kiểm tra <http://localhost:7860/health>. Image chỉ chứa backend, source AI, dữ liệu và model; frontend chạy riêng.
