# Hệ thống gợi ý chuyên ngành CNTT

Hệ thống xếp hạng **Top-3 trong 7 chuyên ngành CNTT** từ điểm **14 môn học** trên thang 0–100. Kết quả kết hợp Random Forest và các luật đã qua cổng chất lượng; người dùng có thể xem giải thích, đối chiếu AI–chuyên gia và lưu lịch sử tùy chọn.

## Công nghệ

| Lớp | Công nghệ | Vai trò |
|---|---|---|
| Frontend | Next.js 16, React 19, Tailwind CSS 4, Base UI, Recharts | Tư vấn, dashboard, lịch sử, quản trị luật |
| API | FastAPI, Uvicorn | Dự đoán, thống kê và API quản trị |
| AI | Random Forest | Xếp hạng 7 chuyên ngành |
| Chuyên gia | Rule Engine | Đối chiếu các luật đã qua kiểm định |
| Dữ liệu | Supabase PostgreSQL; SQLite khi chạy local | Luật và lịch sử gợi ý |


## Chạy dự án

Yêu cầu: Python 3.11+, Node.js 20+.

```powershell
pip install -r requirements.txt
python -m uvicorn backend.main:app --reload --port 8000
```

Mở terminal thứ hai:

```powershell
Set-Location frontend
Copy-Item .env.example .env.local
npm install
npm run dev
```

Truy cập `http://localhost:3000`. API ở `http://localhost:8000`, tài liệu OpenAPI ở `http://localhost:8000/docs`.

Biến môi trường backend:

```env
DATABASE_URL=postgresql://...
ADMIN_PASSWORD=mat-khau-rieng
CORS_ORIGINS=http://localhost:3000
```


## Kiểm thử

```powershell
python -m pytest -q
python -m ruff check src backend tests scripts
Set-Location frontend
npm run lint
npx tsc --noEmit
npm run build
```

Kiểm chứng ngoại tuyến Random Forest, Logistic Regression, hệ luật và Hybrid:

```powershell
python scripts/verify_offline.py
```

Kết quả: [báo cáo kiểm chứng ngoại tuyến](docs/OFFLINE_VERIFICATION.md). Quy trình kiểm chứng chuyên gia tương lai: [golden set 0–3](docs/GOLDEN_SET_PROTOCOL.md).

Phần mềm **sẵn sàng vận hành thử nghiệm**. Trạng thái `NOT_READY` trong báo cáo chỉ áp dụng cho tuyên bố học thuật cuối cùng: dự án chưa có golden set chuyên gia độc lập và external holdout.

## Cấu trúc chính

```text
backend/          FastAPI
frontend/         Next.js
src/              AI, hệ chuyên gia và truy cập dữ liệu
models/           Random Forest đã huấn luyện
data/             dữ liệu nguồn và SQLite local
docs/             tài liệu dự án
scripts/          huấn luyện, hiệu chỉnh và kiểm chứng
supabase/         schema PostgreSQL
tests/            kiểm thử Python
```

## Deploy miễn phí

- Frontend: Vercel, đặt Root Directory là `frontend`.
- Backend: Render Web Service, dùng `Dockerfile` ở thư mục gốc.
- Database: Supabase.

Production: [kbs-thuctap.vercel.app](https://kbs-thuctap.vercel.app). Backend: [kbs-thuctap-api.onrender.com/health](https://kbs-thuctap-api.onrender.com/health).

Hướng dẫn từng bước: [docs/DEPLOY_NEXTJS_FASTAPI.md](docs/DEPLOY_NEXTJS_FASTAPI.md).

Các tài liệu dữ liệu và mô hình: [thống kê dữ liệu](docs/DATASET_STATISTICS.md), [hệ luật](docs/EXPERT_RULES.md), [phân tích luật](docs/RULE_DATA_ANALYSIS.md), [so sánh mô hình](docs/MODEL_COMPARISON.md).

Repository: <https://github.com/hoang23028-lgtm/KBSThucTap>
