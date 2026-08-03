# Chạy dự án local

Yêu cầu: Python 3.11+, Node.js 20+.

Mặc định local dùng hai SQLite riêng: `data/rules/rules.db` cho luật và `data/history/recommendations.db` cho lịch sử. Chỉ đặt `DATABASE_URL` khi cần kết nối Supabase.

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

`scripts/train.py` huấn luyện lại và **ghi đè** `models/random_forest.joblib`. `calibrate_rules.py --apply` ghi metrics/trạng thái vào database đang được `DATABASE_URL` trỏ tới. Nên chạy bản không có `--apply` trước để xem kết quả.

## 4. Chạy bằng Docker

```powershell
docker build -t kbs-thuctap-api .
docker run --rm -p 7860:7860 `
  -e ADMIN_PASSWORD="your-password" `
  -e CORS_ORIGINS="http://localhost:3000" `
  kbs-thuctap-api
```

Kiểm tra `http://localhost:7860/health`. Image Docker chỉ chứa backend, source AI, dữ liệu và model; frontend chạy riêng bằng Next.js.

Không commit `ADMIN_PASSWORD`, `DATABASE_URL`, lịch sử tư vấn hoặc file `.env.local`. Nếu mật khẩu database từng xuất hiện trong ảnh chụp hoặc hội thoại, hãy đổi mật khẩu trên Supabase.
