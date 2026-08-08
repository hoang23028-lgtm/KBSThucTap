# Kiểm chứng tham khảo theo phương pháp University of Toronto

## Mục đích

Áp dụng thiết kế của nghiên cứu *Predicting University Students' Academic Success and Major using Random Forests* để kiểm tra mức thông tin của điểm học phần trong bài toán dự đoán chuyên ngành. Dự án chỉ tham khảo phương pháp; không sử dụng dữ liệu University of Toronto.

- Bài báo: https://arxiv.org/abs/1802.03418
- Dữ liệu đánh giá: 895 sinh viên, 14 môn, 7 chuyên ngành của dự án.
- Split theo sinh viên, phân tầng `60/20/20`: train 537, validation 179, test 179.
- `random_state = 42`.
- Test được giữ nguyên cho mọi nhóm đặc trưng và không dùng để huấn luyện.

## Nhóm đặc trưng

1. **5 môn nền tảng:** lập trình, phương pháp thiết kế chương trình, toán rời rạc, đại số tuyến tính và giải tích.
2. **10 môn nền tảng và lõi:** nhóm 5 môn trên, cộng thống kê, cấu trúc dữ liệu, hệ điều hành, lập trình hướng đối tượng và phân tích thuật toán.
3. **14 môn đầy đủ:** toàn bộ đầu vào hiện tại.

Các nhóm này là phép mô phỏng mức thông tin tăng dần. Bộ dữ liệu không có học kỳ của từng môn nên không được diễn giải 5/10/14 môn là ba mốc thời gian thực tế.

## Kết quả

| Đầu vào | Mô hình | Val Macro F1 | Test Accuracy | Test Balanced Acc | Test Macro F1 | Test Top-3 | Test Log loss |
|---|---|---:|---:|---:|---:|---:|---:|
| 5 môn nền tảng | Baseline theo tỷ lệ lớp | 3,74% | 15,08% | 14,29% | 3,74% | 44,69% | 1.9451 |
| 5 môn nền tảng | Random Forest | 81,11% | 82,12% | 81,98% | 81,89% | 96,09% | 0.6417 |
| 10 môn nền tảng và lõi | Baseline theo tỷ lệ lớp | 3,74% | 15,08% | 14,29% | 3,74% | 44,69% | 1.9451 |
| 10 môn nền tảng và lõi | Random Forest | 85,15% | 88,83% | 88,84% | 88,75% | 100,00% | 0.5345 |
| 14 môn đầy đủ | Baseline theo tỷ lệ lớp | 3,74% | 15,08% | 14,29% | 3,74% | 44,69% | 1.9451 |
| 14 môn đầy đủ | Random Forest | 99,44% | 94,41% | 94,50% | 94,49% | 99,44% | 0.4127 |

Khi tăng từ 5 lên 14 môn, Macro F1 test thay đổi từ 81,89% lên 94,49%. Với 14 môn, chênh Macro F1 giữa validation và test là 4,95%.

## Tầm quan trọng hoán vị trên validation

Mỗi môn được xáo trộn 30 lần trên validation. Giá trị dương cho biết Macro F1 giảm khi mất thông tin của môn đó. Đây là quan hệ dự báo, không phải quan hệ nhân quả.

| Môn học | Giảm Macro F1 trung bình | Độ lệch chuẩn |
|---|---:|---:|
| Artificial Intelligence | 0.1668 | 0.0218 |
| Computer Networks | 0.1173 | 0.0179 |
| Linear Algebra | 0.0636 | 0.0125 |
| Program Design Methods | 0.0586 | 0.0143 |
| Database Technology | 0.0489 | 0.0103 |
| Algorithm and Programming | 0.0463 | 0.0099 |
| Calculus | 0.0433 | 0.0097 |
| Object Oriented Programming | 0.0400 | 0.0088 |
| Algorithm Design and Analysis | 0.0382 | 0.0103 |
| Discrete Mathematics | 0.0315 | 0.0094 |
| Basic Statistics | 0.0186 | 0.0095 |
| Operating System | 0.0129 | 0.0065 |
| Web Development | 0.0125 | 0.0064 |
| Data Structures | 0.0110 | 0.0035 |

## Diễn giải

- Kết quả cao cho thấy nhãn chuyên ngành trong bộ dữ liệu hiện tại có quan hệ rất mạnh với điểm môn học.
- Kết quả không chứng minh điểm số gây ra sự phù hợp với ngành và không thay thế đánh giá chuyên gia.
- Nếu 5 môn đã cho kết quả gần bằng 14 môn, cần kiểm tra nguy cơ nhãn được tạo trực tiếp hoặc gián tiếp từ điểm số.
- Do toàn bộ sinh viên có cùng tiền tố khóa `ST16`, chưa thể thực hiện kiểm định theo khóa nhập học như nghiên cứu Toronto.
- Muốn xác nhận khả năng khái quát hóa cần một khóa sinh viên hoặc một trường độc lập có cùng 14 môn và 7 nhãn.

## Cách chạy lại

```powershell
python scripts/verify_toronto_method.py
```
