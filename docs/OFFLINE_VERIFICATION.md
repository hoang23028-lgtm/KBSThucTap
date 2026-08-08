# Báo cáo kiểm chứng ngoại tuyến

Tài liệu được sinh từ `python scripts/verify_offline.py --bootstrap 5000 --random-state 42`. Không sửa số liệu thủ công mà không chạy lại script.

## Kết luận

**Trạng thái cổng bằng chứng học thuật: `NOT_READY`**. Trạng thái này không phản ánh khả năng khởi chạy của phần mềm. Phương pháp ứng viên được chọn trên validation là **Hybrid**. Test không dùng để chọn tham số RF/LR hoặc trọng số Hybrid; riêng hệ luật có dùng test để kiểm tra độ ổn định và tự tắt luật yếu theo tiêu chuẩn của dự án. Vì vậy kết quả Hybrid là kiểm định nội bộ, chưa phải ước lượng độc lập cuối cùng.

Đây là kiểm chứng kỹ thuật ngoại tuyến, không phải xác nhận của chuyên gia hay khảo sát người dùng. Nhãn hiện tại biểu diễn chuyên ngành đã có trong dữ liệu, không biểu diễn đầy đủ mức phù hợp 0–3 cho cả 7 ngành.

## Dữ liệu và thiết kế thí nghiệm

- 895 sinh viên, 12530 bản ghi, 14 môn, 7 chuyên ngành.
- 895/895 hồ sơ có đủ 14 môn; 0 cặp sinh viên-môn bị trùng; 0 điểm ngoài [0, 100].
- Split phân tầng 60/20/20: train 537, validation 179, test 179; `random_state=42`.
- Random Forest và Logistic Regression học từ train. Chọn giữa RF và Hybrid theo NDCG@3 validation, Brier dùng để phá hòa. Logistic Regression là baseline độc lập.
- Hệ luật dùng prior lớp từ train khi không có luật kích hoạt để các độ đo xác suất vẫn hợp lệ. Coverage luật: validation 64.25%, test 70.39%; tỷ lệ luật đồng thuận Top-1 với RF: validation 56.98%, test 62.01%.

## Kết quả validation

| Phương pháp | Accuracy | Balanced Acc | Macro-F1 | Top-3 | NDCG@3 | MRR@3 | Brier | Log loss | ECE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Random Forest | 99.44% | 99.43% | 99.44% | 100.00% | 99.79% | 99.72% | 0.1650 | 0.3949 | 0.2904 |
| Logistic Regression | 98.32% | 98.29% | 98.32% | 100.00% | 99.38% | 99.16% | 0.0364 | 0.0890 | 0.0489 |
| Hệ luật | 59.22% | 58.60% | 58.75% | 70.95% | 65.96% | 64.25% | 0.4532 | 2.2085 | 0.1082 |
| Hybrid | 99.44% | 99.43% | 99.44% | 100.00% | 99.79% | 99.72% | 0.1354 | 0.3233 | 0.2399 |

## Kết quả test giữ lại

| Phương pháp | Accuracy | Balanced Acc | Macro-F1 | Top-3 | NDCG@3 | MRR@3 | Brier | Log loss | ECE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Random Forest | 94.41% | 94.50% | 94.49% | 99.44% | 97.51% | 96.83% | 0.1759 | 0.4127 | 0.2372 |
| Logistic Regression | 96.09% | 96.08% | 96.08% | 100.00% | 98.48% | 97.95% | 0.0698 | 0.1517 | 0.0428 |
| Hệ luật | 64.25% | 63.74% | 61.90% | 73.74% | 69.65% | 68.25% | 0.4363 | 2.6983 | 0.0937 |
| Hybrid | 94.41% | 94.50% | 94.49% | 99.44% | 97.51% | 96.83% | 0.1557 | 0.3503 | 0.1782 |

Accuracy/F1 đo Top-1; Top-3 đo ngành đúng có nằm trong ba gợi ý; NDCG@3 và MRR@3 thưởng ngành đúng đứng cao hơn. Brier, log loss và ECE càng thấp càng tốt.

## Kết quả theo từng chuyên ngành của Hybrid

| Chuyên ngành | Support | Precision | Recall | F1 | Top-3 Recall |
|---|---:|---:|---:|---:|---:|
| DATA SCIENCE | 27 | 96.30% | 96.30% | 96.30% | 100.00% |
| INTERNET OF THINGS | 25 | 100.00% | 96.00% | 97.96% | 100.00% |
| DATABASE TECHNOLOGY | 24 | 100.00% | 100.00% | 100.00% | 100.00% |
| INTELLIGENT SYSTEM | 27 | 88.46% | 85.19% | 86.79% | 96.30% |
| GAME TECHNOLOGY | 25 | 92.31% | 96.00% | 94.12% | 100.00% |
| NETWORK TECHNOLOGY | 26 | 100.00% | 100.00% | 100.00% | 100.00% |
| SOFTWARE ENGINEERING | 25 | 84.62% | 88.00% | 86.27% | 100.00% |

## Bootstrap ghép cặp

Mỗi phép so sánh dùng đúng các hồ sơ test, lấy mẫu lại phân tầng 5000 lần. Khoảng tin cậy chứa 0 nghĩa là chưa đủ bằng chứng về khác biệt.

| So sánh NDCG@3 | Delta TB | CI 95% | P(phương pháp trước tốt hơn) |
|---|---:|---:|---:|
| Random Forest − Logistic Regression | -0.0097 | [-0.0209, +0.0000] | 2.32% |
| Hybrid − Random Forest | +0.0000 | [+0.0000, +0.0000] | 0.00% |
| Hybrid − Logistic Regression | -0.0096 | [-0.0209, +0.0000] | 1.94% |

## Kiểm định hệ luật

Chuẩn bật luật: support validation và test >= 20; precision validation và test >= 60%; lift validation >= 1,5; chênh precision <= 15 điểm phần trăm. Luật không đạt tự động tắt trong phép đánh giá này.

| Luật | Ngành | Val support | Val precision | Val lift | Test support | Test precision | Gap | Trạng thái |
|---|---|---:|---:|---:|---:|---:|---:|---|
| DS - Nền tảng toán | DATA SCIENCE | 24 | 87.50% | 5.43 | 26 | 96.15% | 8.65% | BẬT |
| DS - Toán và thống kê | DATA SCIENCE | 19 | 84.21% | 5.15 | 19 | 94.74% | 10.53% | TẮT |
| DS - Toán rất cao | DATA SCIENCE | 10 | 100.00% | 5.69 | 13 | 100.00% | 0.00% | TẮT |
| IS - AI và thuật toán | INTELLIGENT SYSTEM | 29 | 72.41% | 4.56 | 22 | 81.82% | 9.40% | BẬT |
| IS - AI, thuật toán và thống kê | INTELLIGENT SYSTEM | 25 | 76.00% | 4.74 | 20 | 90.00% | 14.00% | BẬT |
| NET - Mạng cao | NETWORK TECHNOLOGY | 20 | 85.00% | 5.62 | 27 | 70.37% | 14.63% | BẬT |
| NET - Mạng rất cao | NETWORK TECHNOLOGY | 12 | 83.33% | 5.26 | 17 | 82.35% | 0.98% | TẮT |
| NET - Mạng mạnh, CSDL thấp | NETWORK TECHNOLOGY | 15 | 93.33% | 6.01 | 15 | 86.67% | 6.67% | TẮT |
| DB - CSDL và lập trình hướng đối tượng | DATABASE TECHNOLOGY | 21 | 66.67% | 4.63 | 30 | 66.67% | 0.00% | BẬT |
| DB - CSDL chuyên sâu | DATABASE TECHNOLOGY | 12 | 83.33% | 5.47 | 12 | 91.67% | 8.33% | TẮT |
| DB - CSDL mạnh, Mạng thấp | DATABASE TECHNOLOGY | 13 | 92.31% | 6.10 | 16 | 100.00% | 7.69% | TẮT |
| IoT - Kết nối và dữ liệu | INTERNET OF THINGS | 16 | 75.00% | 4.70 | 16 | 75.00% | 0.00% | TẮT |
| IoT - Kết nối và dữ liệu mạnh | INTERNET OF THINGS | 4 | 100.00% | 4.92 | 9 | 100.00% | 0.00% | TẮT |
| GAME - Nền tảng lập trình | GAME TECHNOLOGY | 41 | 31.71% | 2.21 | 38 | 26.32% | 5.39% | TẮT |
| IoT - Lập trình, dữ liệu và kết nối | INTERNET OF THINGS | 27 | 74.07% | 4.82 | 28 | 67.86% | 6.22% | BẬT |
| SE - Nền tảng phát triển phần mềm | SOFTWARE ENGINEERING | 22 | 68.18% | 4.56 | 24 | 62.50% | 5.68% | BẬT |
| SE - Lập trình chuyên sâu | SOFTWARE ENGINEERING | 5 | 100.00% | 5.40 | 3 | 100.00% | 0.00% | TẮT |

## Cổng chấp nhận

| Điều kiện | Kết quả | Ngưỡng | Đạt |
|---|---:|---:|:---:|
| Dữ liệu hợp lệ và đầy đủ | 100.0% | 100% hồ sơ đủ 14 môn, không lỗi | Có |
| Top-3 Accuracy trên test | 99.4% | >= 75% | Có |
| F1 macro trên test | 94.5% | >= 50% | Có |
| Recall Top-3 thấp nhất theo ngành | 96.3% | >= 50% | Có |
| Chênh lệch validation-test NDCG@3 | 0.023 | <= 0.05 | Có |
| Độ hiệu chỉnh hữu hạn | Brier=0.156; Log loss=0.350; ECE=0.178 | Các chỉ số hữu hạn | Có |
| Không kém baseline có ý nghĩa | delta NDCG@3=-0.010; CI95% [-0.021, +0.000] | Cận dưới CI95% >= -0.01 | Không |
| Luật bật đều đạt chuẩn | 7/17 luật bật | Không bật luật chưa đạt chuẩn | Có |

## Giới hạn và bước xác nhận còn thiếu

1. Chưa có bộ hồ sơ được ít nhất hai chuyên gia chấm độc lập theo thang 0–3 cho từng ngành.
2. Chưa đo độ đồng thuận giữa chuyên gia bằng weighted Cohen's kappa/Krippendorff's alpha.
3. Chưa có khảo sát sinh viên về mức hữu ích của Top-3 và lý do tư vấn.
4. Kết quả phản ánh tương quan trong dữ liệu lịch sử; không chứng minh điểm số gây ra sự phù hợp nghề nghiệp.
5. Khi có golden set 0–3, cần dùng NDCG@3 trên mức phù hợp đa ngành làm chỉ số chính và giữ nguyên test đó cho đúng một lần đánh giá cuối.
6. Do tiêu chuẩn luật hiện tại kiểm tra cả validation và test, cần thêm một external holdout mới trước khi tuyên bố khả năng khái quát hóa của Hybrid.
