# Quickstart

Hướng dẫn nhanh để chạy ứng dụng.

## Prerequisites

- Python 3.10+
- Cài đặt dependencies:

```bash
pip install -r requirements.txt
```

## 1. Chuẩn bị mô hình

Repository đã có `models/random_forest.joblib`. Chỉ chạy lệnh sau khi model chưa tồn
tại hoặc khi chủ động muốn huấn luyện và ghi đè artifact:

```bash
python scripts/train.py
```

Kết quả:

- Cập nhật `models/random_forest.joblib`
- In ra best hyperparameters và metrics
- Khởi tạo `data/rules/rules.db` nếu chưa tồn tại

Dashboard chỉ hiển thị kết quả đánh giá và không có chức năng huấn luyện lại mô hình.

## 2. Cấu hình mật khẩu quản trị

```powershell
# Windows PowerShell
$env:ADMIN_PASSWORD = "your-password"
```

Hoặc tạo `.streamlit/secrets.toml`:

```toml
ADMIN_PASSWORD = "your-password"
```

`.streamlit/secrets.toml` đã được `.gitignore` loại trừ và không được commit.

Để dùng Supabase thay SQLite, thêm URI Session pooler:

```toml
DATABASE_URL = "postgresql://postgres.PROJECT_REF:PASSWORD@HOST.pooler.supabase.com:5432/postgres"
```

Xem quy trình đầy đủ trong `docs/SUPABASE_DEPLOYMENT.md`.

## 3. Chạy ứng dụng Streamlit

```bash
streamlit run app/Home.py
```

> Luôn chạy từ thư mục gốc để `src` được import chính xác.

Các trang chính:

- `Home`: tổng quan và luồng xử lý.
- `Recommendation`: nhập điểm và xem giải thích kết quả.
- `Dashboard`: xem dữ liệu và đánh giá model ở chế độ chỉ đọc.
- `Rule Management`: sau khi đăng nhập, chỉ có `Danh sách luật` và `Thêm luật mới`;
  không có tab tìm kiếm.

## 4. Kiểm tra database

```bash
python -c "import sqlite3; conn = sqlite3.connect('data/rules/rules.db'); cur = conn.cursor(); cur.execute('SELECT COUNT(*) FROM rules'); print('rules', cur.fetchone()[0]); conn.close();"

python -c "import sqlite3; conn = sqlite3.connect('data/history/recommendations.db'); cur = conn.cursor(); cur.execute('SELECT COUNT(*) FROM recommendations'); print('recommendations', cur.fetchone()[0]); conn.close();"
```

## 5. Quick config tweaks

- Thay `max_size` trong `src/cache.py` để điều chỉnh bộ nhớ cache.
- Tăng `n_iter` trong `scripts/train.py` để thử thêm lựa chọn hyperparameters.
- Chạy `python scripts/calibrate_rules.py --apply` sau khi thay đổi điều kiện luật.
- Chạy `python scripts/evaluate_hybrid_weights.py` để tái lập thử nghiệm tỷ lệ AI/chuyên gia.
- Chạy `python scripts/compare_models.py` để tái lập thử nghiệm Logistic Regression và XGBoost.

## 6. Troubleshooting

- `Database is locked`: đóng các kết nối SQLite trước khi chạy script khác.
- `ModuleNotFoundError`: chạy lệnh từ thư mục gốc hoặc kiểm tra `PYTHONPATH`.
- Trang Quản trị không đăng nhập được: kiểm tra `ADMIN_PASSWORD` đã được set.

## 7. Commands summary

```powershell
python scripts/train.py
python scripts/calibrate_rules.py --apply
python scripts/evaluate_hybrid_weights.py
python scripts/compare_models.py
python scripts/migrate_to_supabase.py
python -m pytest -q
$env:ADMIN_PASSWORD = "your-password"
streamlit run app/Home.py
```
