# Thử nghiệm Logistic Regression và XGBoost

Đây là thí nghiệm so sánh bổ sung. Artifact đang được backend nạp vẫn là Random Forest tại `models/random_forest.joblib`; script này không thay đổi model production.

## Thiết lập

- Dữ liệu: 895 sinh viên, 14 môn học, 7 chuyên ngành.
- Split phân tầng: train 537, validation 179, test 179.
- `random_state = 42`.
- Thư viện: scikit-learn 1.5.2, XGBoost 2.1.2.
- Chọn siêu tham số bằng 5-fold CV trên tập train, tối ưu F1-macro.
- Validation và test không tham gia huấn luyện hoặc chọn siêu tham số.
- Logistic Regression chuẩn hóa đặc trưng bằng StandardScaler.

## Kết quả

| Mô hình | CV F1 | Val Accuracy | Val F1 | Val Log loss | Val Brier | Val Top-3 | Test Accuracy | Test F1 | Test Log loss | Test Brier | Test Top-3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Logistic Regression | 95,79% ± 1,47% | 98,88% | 98,89% | 0,2159 | 0,0789 | 100,00% | 95,53% | 95,56% | 0,2669 | 0,1095 | 99,44% |
| XGBoost | 92,98% ± 1,09% | 96,65% | 96,67% | 0,1156 | 0,0561 | 100,00% | 92,74% | 92,75% | 0,1953 | 0,1091 | 100,00% |

## Chi tiết

### Logistic Regression

- Tham số tốt nhất: `model__C=0.1`.
- Test precision-macro: 95,70%.
- Test recall-macro: 95,60%.
- Test F1-weighted: 95,55%.

### XGBoost

- Tham số tốt nhất: `colsample_bytree=0.8`, `learning_rate=0.1`, `max_depth=2`, `n_estimators=200`, `subsample=1.0`.
- Test precision-macro: 92,90%.
- Test recall-macro: 92,74%.
- Test F1-weighted: 92,71%.

## Kết luận

Theo F1-macro trên validation, **Logistic Regression** là mô hình tốt hơn trong hai mô hình thử nghiệm. Kết luận cuối cùng vẫn phải đối chiếu với Random Forest trên cùng split và không được chọn mô hình dựa trên test.

Log loss và Brier càng thấp càng tốt; Accuracy, F1 và Top-3 càng cao càng tốt. Kết quả chỉ phản ánh bộ dữ liệu hiện tại, chưa chứng minh khả năng tổng quát tại một trường hoặc khóa sinh viên khác.

## Tái lập

```powershell
python scripts/compare_models.py
```

File này được sinh từ lệnh trên, `random_state=42`.
