# Chạy dự án local

Yêu cầu: Python 3.11+, Node.js 20+.

## 1. Backend

Từ thư mục gốc:

```powershell
pip install -r requirements.txt
$env:ADMIN_PASSWORD = "your-password"
# Tùy chọn: bỏ dòng này để dùng SQLite local
$env:DATABASE_URL = "postgresql://postgres.PROJECT_REF:PASSWORD@HOST.pooler.supabase.com:5432/postgres"
python -m uvicorn backend.main:app --reload --port 8000
```

Kiểm tra `http://localhost:8000/health` và tài liệu API tại
`http://localhost:8000/docs`.

## 2. Frontend

Mở terminal thứ hai:

```powershell
Set-Location frontend
Copy-Item .env.example .env.local
npm install
npm run dev
```

Truy cập `http://localhost:3000`.

## 3. Lệnh bảo trì

```powershell
python scripts/train.py
python scripts/calibrate_rules.py --apply
python scripts/verify_offline.py
python scripts/migrate_to_supabase.py
python -m pytest -q
python -m ruff check src backend scripts tests
```

Không commit `ADMIN_PASSWORD`, `DATABASE_URL`, lịch sử tư vấn hoặc file `.env.local`.
