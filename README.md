# Hệ thống Gợi ý Chuyên ngành CNTT

Mô tả ngắn: dự án kết hợp một lớp Expert System và một mô hình Random Forest để gợi ý chuyên ngành cho sinh viên dựa trên điểm các môn học.

## Overview

Dự án cung cấp:

- Một engine chuyên gia lưu trữ luật trong SQLite và suy diễn.
- Một mô hình máy học được huấn luyện với hyperparameter tuning.
- Một hybrid engine kết hợp đầu ra của hai thành phần trên.
- Giao diện Streamlit để nhập điểm, xem kết quả, đánh giá mô hình và quản trị luật.

## Chức năng giao diện hiện tại

- **Home:** giới thiệu hệ thống, luồng xử lý và các chuyên ngành được hỗ trợ.
- **Recommendation:** nhập 14 điểm môn học, nhận xếp hạng chuyên ngành, giải thích XAI,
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

> Database SQLite (`data/rules/rules.db`, `data/history/recommendations.db`) được tạo tự động khi chạy lần đầu. Nếu `rules.db` trống, hệ thống sẽ seed luật mặc định.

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
| Expert Layer | SQLite + Rule Engine | Quản lý luật, suy diễn và giải thích gợi ý |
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
├── scripts/                # Train, phân tích luật, hiệu chỉnh và đánh giá tỷ lệ lai
├── tests/                  # Kiểm thử hồi quy
├── EXPERT_RULES.md         # Quy ước xây dựng luật
├── RULESET_RESEARCH.md     # Cơ sở và kết quả đánh giá tập luật
├── requirements.txt
└── README.md
```

## Usage

- Huấn luyện: `python scripts/train.py`
- Chạy app: `streamlit run app/Home.py`
- Phân tích luật: `python scripts/analyze_rules_quality.py`
- Hiệu chỉnh luật: `python scripts/calibrate_rules.py --apply`
- Đánh giá tỷ lệ lai: `python scripts/evaluate_hybrid_weights.py`

Việc huấn luyện và ghi đè `models/random_forest.joblib` chỉ thực hiện bằng script CLI;
giao diện Dashboard không thay đổi model.

## Thử nghiệm tỷ lệ AI / Hệ chuyên gia

Thử nghiệm sử dụng split phân tầng cố định `60/20/20` với `random_state=42`:

- Train: 537 sinh viên.
- Validation: 179 sinh viên, dùng để chọn tỷ lệ.
- Test: 179 sinh viên, chỉ dùng để báo cáo kết quả cuối.
- Random Forest được huấn luyện lại trên train bằng bộ `best_params` đang lưu trong model artifact.
- Hệ chuyên gia sử dụng tập luật hiện tại trong `data/rules/rules.db`.
- Chỉ trộn điểm khi hệ chuyên gia có bằng chứng và cùng chuyên ngành đứng đầu với AI. Khi không đồng thuận, kết quả giữ nguyên 100% AI.
- Tiêu chí chọn tỷ lệ là multiclass Brier score trên validation; log loss dùng làm tiêu chí phụ. Cả hai chỉ số đều càng thấp càng tốt.

Độ bao phủ của hệ chuyên gia là 59,22% trên validation và 67,04% trên test. Tỷ lệ AI và hệ chuyên gia đồng thuận lần lượt là 53,63% và 59,22%.

| AI / Chuyên gia | Val F1 | Val Log loss | Val Brier | Test Accuracy | Test F1 | Test Log loss | Test Brier |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 / 0 | 0,9944 | 0,3949 | 0,1650 | 0,9441 | 0,9449 | 0,4127 | 0,1759 |
| 95 / 5 | 0,9944 | 0,3885 | 0,1611 | 0,9441 | 0,9449 | 0,4051 | 0,1715 |
| 90 / 10 | 0,9944 | 0,3825 | 0,1576 | 0,9441 | 0,9449 | 0,3978 | 0,1675 |
| 85 / 15 | 0,9944 | 0,3767 | 0,1544 | 0,9441 | 0,9449 | 0,3908 | 0,1639 |
| 80 / 20 | 0,9944 | 0,3712 | 0,1516 | 0,9441 | 0,9449 | 0,3841 | 0,1606 |
| 75 / 25 | 0,9944 | 0,3659 | 0,1491 | 0,9441 | 0,9449 | 0,3777 | 0,1576 |
| 70 / 30 | 0,9944 | 0,3608 | 0,1470 | 0,9441 | 0,9449 | 0,3716 | 0,1551 |
| 65 / 35 | 0,9944 | 0,3560 | 0,1453 | 0,9441 | 0,9449 | 0,3657 | 0,1529 |
| 60 / 40 | 0,9944 | 0,3513 | 0,1439 | 0,9441 | 0,9449 | 0,3600 | 0,1510 |
| 55 / 45 | 0,9944 | 0,3469 | 0,1428 | 0,9441 | 0,9449 | 0,3546 | 0,1495 |
| 50 / 50 | 0,9944 | 0,3426 | 0,1421 | 0,9441 | 0,9449 | 0,3494 | 0,1484 |
| 45 / 55 | 0,9944 | 0,3385 | 0,1418 | 0,9441 | 0,9449 | 0,3445 | 0,1477 |
| **40 / 60** | **0,9944** | **0,3346** | **0,1417** | **0,9441** | **0,9449** | **0,3398** | **0,1473** |
| 35 / 65 | 0,9944 | 0,3308 | 0,1421 | 0,9441 | 0,9449 | 0,3354 | 0,1472 |
| 30 / 70 | 0,9944 | 0,3272 | 0,1428 | 0,9441 | 0,9449 | 0,3312 | 0,1475 |
| 25 / 75 | 0,9944 | 0,3238 | 0,1439 | 0,9441 | 0,9449 | 0,3274 | 0,1482 |
| 20 / 80 | 0,9944 | 0,3205 | 0,1453 | 0,9441 | 0,9449 | 0,3239 | 0,1492 |
| 15 / 85 | 0,9944 | 0,3174 | 0,1470 | 0,9441 | 0,9449 | 0,3210 | 0,1506 |
| 10 / 90 | 0,9944 | 0,3145 | 0,1491 | 0,9441 | 0,9449 | 0,3189 | 0,1524 |
| 5 / 95 | 0,9944 | 0,3117 | 0,1516 | 0,9441 | 0,9449 | 0,3185 | 0,1545 |
| 0 / 100 | 0,9944 | 0,3091 | 0,1544 | 0,9441 | 0,9449 | 0,4929 | 0,1570 |

### Kết luận

Tỷ lệ được chọn trên validation là **40% AI / 60% hệ chuyên gia trong các trường hợp đồng thuận**. Trên test, tỷ lệ này đạt Accuracy 94,41%, F1-macro 94,49%, log loss 0,3398, multiclass Brier 0,1473 và top-3 accuracy 99,44%.

So với tỷ lệ cũ 60% AI / 40% chuyên gia, chuyên ngành đứng đầu không thay đổi, nhưng log loss giảm từ 0,3600 xuống 0,3398 và Brier giảm từ 0,1510 xuống 0,1473. Tỷ lệ 100% chuyên gia trong vùng đồng thuận không được chọn dù validation log loss thấp, vì Brier xấu hơn và test log loss tăng mạnh do phân phối điểm chuyên gia thưa, có nhiều lớp nhận điểm bằng 0.

Kết quả này là đánh giá nội bộ trên một split cố định, chưa thay thế kiểm thử trên khóa sinh viên độc lập. Ứng dụng hiện được cấu hình 40% AI / 60% chuyên gia trong vùng đồng thuận theo kết quả này. Các metrics `96,65%` của model artifact trên Dashboard dùng split 80/20 của quy trình huấn luyện model, nên không được so sánh trực tiếp với kết quả 60/20/20 trong bảng trên.

## Contact

Repository: `https://github.com/hoang23028-lgtm/KBSThucTap`
