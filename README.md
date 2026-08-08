# Hệ thống gợi ý chuyên ngành CNTT

Ứng dụng xếp hạng **Top-3 trong 7 chuyên ngành CNTT** từ điểm **14 môn học** trên thang 0–100. Kết quả kết hợp Random Forest với các luật chuyên gia đã vượt cổng chất lượng; hệ thống luôn trình bày kết quả dưới dạng gợi ý tham khảo, không thay thế quyết định của sinh viên hoặc cố vấn.

## Chức năng

- Nhập đủ 14 điểm và nhận Top-3 chuyên ngành.
- Xem điểm AI, điểm chuyên gia, luật kích hoạt và các môn quan trọng toàn cục.
- Lưu lịch sử khi người dùng chủ động đồng ý.
- Xem thống kê dữ liệu, độ đo mô hình và ma trận nhầm lẫn.
- Quản trị luật bằng mật khẩu chỉ lưu ở backend.

## Kiến trúc

| Lớp | Công nghệ | Vai trò |
|---|---|---|
| Frontend | Next.js 16.2, React 19.2, TypeScript, Tailwind CSS 4, Base UI, Recharts | Giao diện tư vấn, dashboard, lịch sử và quản trị |
| Backend | FastAPI, Uvicorn | API suy luận, thống kê, lịch sử và quản trị luật |
| AI | scikit-learn Random Forest | Xếp hạng 7 chuyên ngành |
| Hệ chuyên gia | Rule engine trong `src/expert_system.py` | Kiểm tra và bổ sung bằng chứng theo luật |
| Lưu trữ | Supabase PostgreSQL hoặc SQLite local | Lưu luật và lịch sử tư vấn |

Production dùng kiến trúc `Vercel → Render → Supabase`. Local dùng hai SQLite: `data/rules/rules.db` và `data/history/recommendations.db`.

## Chạy local

Yêu cầu: Python 3.11 và Node.js 20 trở lên.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:ADMIN_PASSWORD = "change-this-password"
$env:CORS_ORIGINS = "http://localhost:3000"
python -m uvicorn backend.main:app --reload --port 8000
```

Terminal thứ hai:

```powershell
Set-Location frontend
Copy-Item .env.example .env.local
npm ci
npm run dev
```

Mở <http://localhost:3000>. API ở <http://localhost:8000>; OpenAPI ở <http://localhost:8000/docs>. Không đặt `DATABASE_URL` nếu muốn dùng SQLite local.

## Kiểm tra chất lượng

```powershell
python -m pytest -q
python -m ruff check src backend tests scripts
Set-Location frontend
npm run lint
npx tsc --noEmit
npm run build
```

Lần kiểm tra gần nhất trong workspace: **39 test Python đạt**, Ruff đạt, ESLint/TypeScript đạt và Next.js production build thành công.

Các lệnh thực nghiệm:

```powershell
python scripts/verify_offline.py
python scripts/compare_models.py
python scripts/evaluate_hybrid_weights.py
python scripts/calibrate_rules.py
```

`scripts/train.py` ghi đè `models/random_forest.joblib`; chỉ chạy khi chủ động huấn luyện lại và đánh giá lại artifact.

## Trạng thái bằng chứng

- Dữ liệu: 895 sinh viên, 12.530 bản ghi, 14 môn, 7 nhãn.
- Artifact production: Random Forest, split 80/20, test Accuracy 96,65%, F1-macro 96,68%.
- Kiểm chứng 60/20/20: Hybrid đạt test F1-macro 94,49% và Top-3 99,44%.
- Bộ luật local: 17 luật, 7 luật đạt cổng và đang bật.
- Cổng học thuật: `NOT_READY` vì chưa có golden set chuyên gia độc lập và external holdout.

Các con số trên phản ánh bộ dữ liệu hiện tại, không chứng minh quan hệ nhân quả hoặc khả năng khái quát sang trường khác.

## Tài liệu

- [Chạy local](docs/QUICKSTART.md)
- [Deploy Next.js + FastAPI](docs/DEPLOY_NEXTJS_FASTAPI.md)
- [Khôi phục dự án sau thời gian không sử dụng](docs/RESTART_PROJECT.md)
- [Thống kê dữ liệu](docs/DATASET_STATISTICS.md)
- [So sánh mô hình](docs/MODEL_COMPARISON.md)
- [Kiểm chứng ngoại tuyến](docs/OFFLINE_VERIFICATION.md)
- [Kiểm chứng tham khảo theo phương pháp University of Toronto](docs/TORONTO_METHOD_REFERENCE.md)
- [Thiết kế và kiểm định luật](docs/EXPERT_RULES.md)
- [Phân tích hệ luật](docs/RULE_DATA_ANALYSIS.md)
- [Nguồn tri thức của tập luật](docs/RULESET_RESEARCH.md)
- [Quy trình golden set](docs/GOLDEN_SET_PROTOCOL.md)
- [Cấu hình Supabase](docs/SUPABASE_DEPLOYMENT.md)

## Triển khai hiện tại

- Frontend: <https://kbs-thuctap.vercel.app>
- Backend health: <https://kbs-thuctap-api.onrender.com/health>
- Repository: <https://github.com/hoang23028-lgtm/KBSThucTap>

Không commit `ADMIN_PASSWORD`, `DATABASE_URL`, `.env.local` hoặc dữ liệu nhận dạng sinh viên.
