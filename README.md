# Hệ thống Gợi ý Chuyên ngành CNTT

Mô tả ngắn: dự án kết hợp một lớp Expert System và một mô hình Random Forest để gợi ý chuyên ngành cho sinh viên dựa trên điểm các môn học.

## Overview

Dự án cung cấp:

- Một engine chuyên gia lưu trữ luật trong Supabase PostgreSQL, có SQLite fallback khi chạy local.
- Một mô hình máy học được huấn luyện với hyperparameter tuning.
- Một hybrid engine kết hợp đầu ra của hai thành phần trên.
- Giao diện Streamlit để nhập điểm, xem kết quả, đánh giá mô hình và quản trị luật.

## Chức năng giao diện hiện tại

- **Home:** giới thiệu hệ thống, luồng xử lý và các chuyên ngành được hỗ trợ.
- **Recommendation:** nhập 14 điểm môn học, nhận Top-3 ngành có điểm xếp hạng cao nhất, giải thích XAI,
  luật được kích hoạt và so sánh AI/chuyên gia/hybrid.
- **Dashboard:** xem dữ liệu, metrics, feature importance, ma trận nhầm lẫn và báo cáo
  phân loại. Dashboard chỉ đọc, không cung cấp chức năng huấn luyện lại mô hình.
- **Rule Management:** yêu cầu mật khẩu quản trị; gồm hai tab `Danh sách luật` và
  `Thêm luật mới`. Quản trị viên có thể thêm, sửa, xóa và bật/tắt luật; giao diện không
  có chức năng tìm kiếm.

## Prerequisites

- Python 3.10+
- Các thư viện trong `requirements.txt` (scikit-learn, pandas, streamlit, joblib,...)

## Quick Setup

Chạy các lệnh sau từ thư mục gốc của dự án:

```powershell
pip install -r requirements.txt
python scripts/train.py               # huấn luyện và lưu model (nếu chưa có)
$env:ADMIN_PASSWORD = "your-password" # Windows — bắt buộc cho trang Quản trị
streamlit run app/Home.py             # khởi động web UI
```

> Khi có `DATABASE_URL`, ứng dụng dùng Supabase PostgreSQL. Nếu không, hai database SQLite local được
> tạo tự động; bảng `rules` trống sẽ được seed bằng luật mặc định.

### Mật khẩu quản trị

Trang **Quản trị luật** yêu cầu `ADMIN_PASSWORD` qua biến môi trường (xem `.env.example`) hoặc `.streamlit/secrets.toml`:

```toml
ADMIN_PASSWORD = "your-password"
```

Không commit `.streamlit/secrets.toml`; đường dẫn này đã được khai báo trong `.gitignore`.

## Architecture

| Thành phần | Công nghệ | Vai trò |
|---|---|---|
| AI Layer | Random Forest | Dự đoán chuyên ngành từ dữ liệu điểm số |
| Expert Layer | Supabase PostgreSQL + Rule Engine | Quản lý luật, suy diễn và giải thích gợi ý |
| Hybrid Engine | Kết hợp Expert + ML | So sánh và trộn kết quả đề xuất |
| Giao diện | Streamlit | Nhập điểm, dashboard, quản trị luật |

## Project Structure

```text
ThucTapTotNghiep/
├── app/                    # Streamlit app + pages + utils/charts
├── src/                    # Core: config, database, expert, hybrid, ml, cache
│   ├── default_rules.py    # Luật mặc định (tách riêng)
│   ├── formatting.py       # Định dạng số dùng chung cho giao diện
│   ├── rule_quality.py     # Đánh giá và hiệu chỉnh trọng số luật
│   └── rule_utils.py       # Parse/chuẩn hóa luật
├── data/
│   ├── raw/data.csv
│   ├── rules/rules.db
│   └── history/recommendations.db
├── models/random_forest.joblib
├── scripts/                # Huấn luyện, hiệu chỉnh và các thí nghiệm
├── supabase/schema.sql     # Schema PostgreSQL cho Supabase
├── tests/                  # Kiểm thử hồi quy
├── docs/                   # Toàn bộ tài liệu và báo cáo, trừ README
├── requirements.txt
└── README.md
```

## Usage

- Huấn luyện: `python scripts/train.py`
- Chạy app: `streamlit run app/Home.py`
- Phân tích luật: `python scripts/analyze_rules_quality.py`
- Hiệu chỉnh luật: `python scripts/calibrate_rules.py --apply`
- Đánh giá tỷ lệ lai: `python scripts/evaluate_hybrid_weights.py`
- So sánh Logistic Regression và XGBoost: `python scripts/compare_models.py`
- Migrate SQLite sang Supabase: `python scripts/migrate_to_supabase.py --apply`

Tài liệu chính: [thống kê dữ liệu](docs/DATASET_STATISTICS.md),
[hệ luật](docs/EXPERT_RULES.md), [phân tích luật](docs/RULE_DATA_ANALYSIS.md) và
[so sánh mô hình](docs/MODEL_COMPARISON.md). Cấu hình database được mô tả tại
[SUPABASE_DEPLOYMENT.md](docs/SUPABASE_DEPLOYMENT.md).

Việc huấn luyện và ghi đè `models/random_forest.joblib` chỉ thực hiện bằng script CLI;
giao diện Dashboard không thay đổi model.

## Thử nghiệm tỷ lệ AI / Hệ chuyên gia

Thử nghiệm sử dụng split phân tầng cố định `60/20/20` với `random_state=42`:

- Train: 537 sinh viên.
- Validation: 179 sinh viên, dùng để chọn tỷ lệ.
- Test: 179 sinh viên, chỉ dùng để báo cáo kết quả cuối.
- Random Forest được huấn luyện lại trên train bằng bộ `best_params` đang lưu trong model artifact.
- Hệ chuyên gia sử dụng tập luật trong database đang cấu hình.
- Chỉ trộn điểm khi hệ chuyên gia có bằng chứng và cùng chuyên ngành đứng đầu với AI. Khi không đồng thuận, kết quả giữ nguyên 100% AI.
- Tiêu chí chọn tỷ lệ là multiclass Brier score trên validation; log loss dùng làm tiêu chí phụ. Cả hai chỉ số đều càng thấp càng tốt.

Độ bao phủ của hệ chuyên gia là 64,25% trên validation và 70,39% trên test. Tỷ lệ AI và hệ chuyên gia đồng thuận lần lượt là 56,98% và 62,01%.

| AI / Chuyên gia | Val F1 | Val Log loss | Val Brier | Test Accuracy | Test F1 | Test Log loss | Test Brier |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 / 0 | 0,9944 | 0,3949 | 0,1650 | 0,9441 | 0,9449 | 0,4127 | 0,1759 |
| 60 / 40 | 0,9944 | 0,3428 | 0,1386 | 0,9441 | 0,9449 | 0,3660 | 0,1557 |
| **40 / 60** | **0,9944** | **0,3233** | **0,1354** | **0,9441** | **0,9449** | **0,3503** | **0,1558** |

### Kết luận

Tỷ lệ được chọn trên validation là **40% AI / 60% hệ chuyên gia trong các trường hợp đồng thuận**. Trên test, tỷ lệ này đạt Accuracy 94,41%, F1-macro 94,49%, log loss 0,3503, multiclass Brier 0,1558 và top-3 accuracy 99,44%.

## Contact

Repository: `https://github.com/hoang23028-lgtm/KBSThucTap`
