# Quan sát hệ luật chuyên gia trên dữ liệu

Số liệu dưới đây dùng `data/raw/data.csv`, split cố định và bộ luật phiên bản `2026.08`. Đây là kiểm chứng nội bộ, không phải đánh giá của hội đồng chuyên gia.

## Phạm vi đánh giá

- Dữ liệu: 895 sinh viên, 14 môn học, 7 chuyên ngành.
- Tổng số luật: 17; đang bật 7, đang tắt 10.
- Split phân tầng `60/20/20`, `random_state = 42`:
  - Train: 537 sinh viên.
  - Validation: 179 sinh viên.
  - Test: 179 sinh viên.
- Luật được đánh giá bằng support, precision, lift và độ chênh precision giữa validation/test.

## Kết quả tổng quan

| Chỉ số | Kết quả |
|---|---:|
| Sinh viên kích hoạt ít nhất một luật | 605/895 (67,6%) |
| Sinh viên kích hoạt từ hai luật trở lên | 125/895 (14,0%) |
| Sinh viên kích hoạt luật hướng đến nhiều ngành | 125/895 (14,0%) |
| Hệ chuyên gia dự đoán đúng trên trường hợp có kết luận | 521/605 (86,1%) |
| Đúng nếu tính cả trường hợp hệ chuyên gia không kết luận | 521/895 (58,2%) |

Mức 86,1% là độ chính xác có điều kiện trên các trường hợp có luật kích hoạt. Kết quả này được đo trên
cùng nguồn dữ liệu dùng để xây dựng luật nên không đại diện cho độ chính xác khi áp dụng ở trường khác.

## Độ phủ theo chuyên ngành

| Chuyên ngành thực tế | Có luật kích hoạt | Luật Top-1 đúng |
|---|---:|---:|
| Khoa học Dữ liệu | 91,9% | 88,9% |
| Công nghệ Cơ sở dữ liệu | 65,5% | 62,2% |
| Công nghệ Game | 10,4% | 0,0% |
| Hệ thống Thông minh | 77,2% | 59,6% |
| Internet vạn vật | 75,6% | 54,3% |
| Công nghệ Mạng | 75,8% | 72,7% |
| Kỹ thuật Phần mềm | 73,6% | 67,2% |

Hai luật đã hiệu chỉnh giúp hệ chuyên gia có bằng chứng cho IoT và Kỹ thuật Phần mềm. Luật duy nhất dành cho
Công nghệ Game có precision thấp nên đang tắt; hệ chuyên gia hiện không chủ động kết luận ngành Game.

## Các luật đủ bằng chứng

Tiêu chuẩn đề xuất cho quy mô dữ liệu hiện tại:

- Validation support tối thiểu 20 sinh viên.
- Precision validation và test tối thiểu 60%.
- Validation lift tối thiểu 1,5.
- Chênh lệch precision validation/test không quá 15 điểm phần trăm.

| Luật | Validation support | Validation precision | Test support | Test precision | Precision gap |
|---|---:|---:|---:|---:|---:|
| DS - Nền tảng toán | 24 | 87,5% | 26 | 96,2% | 8,7% |
| IS - AI và thuật toán | 29 | 72,4% | 22 | 81,8% | 9,4% |
| IS - AI, thuật toán và thống kê | 25 | 76,0% | 20 | 90,0% | 14,0% |
| NET - Mạng cao | 20 | 85,0% | 27 | 70,4% | 14,6% |
| DB - CSDL và lập trình hướng đối tượng | 21 | 66,7% | 30 | 66,7% | 0,0% |
| IoT - Lập trình, dữ liệu và kết nối | 27 | 74,1% | 28 | 67,9% | 6,2% |
| SE - Nền tảng phát triển phần mềm | 22 | 68,2% | 24 | 62,5% | 5,7% |

Đây là 7 luật được giữ làm bằng chứng chính. Ngưỡng support 20 phù hợp với tập 895 sinh viên; luật mới
được chọn bằng tập train rồi mới đối chiếu trên validation và test.

## Luật có kết quả cao nhưng support thấp

| Luật | Validation | Test | Nhận xét |
|---|---:|---:|---|
| DS - Toán rất cao | 10/10 | 13/13 | Precision 100% nhưng mẫu nhỏ |
| DB - CSDL mạnh, Mạng thấp | 12/13 | 16/16 | Tín hiệu tốt, chưa đủ support |
| IoT - Kết nối và dữ liệu mạnh | 4/4 | 9/9 | Đang tắt; không dùng 4/4 làm bằng chứng chắc chắn |
| SE - Lập trình chuyên sâu | 5/5 | 3/3 | Precision 100% nhưng không có ý nghĩa ổn định |

Các tỷ lệ 4/4, 5/5, 10/10 hoặc 13/13 không được dùng để khẳng định luật chắc chắn.

## Luật không đạt

`GAME - Nền tảng lập trình` kích hoạt 205 sinh viên nhưng chỉ đúng 60 trường hợp, precision toàn bộ dữ
liệu là 29,3%. Trên validation, precision là 31,7%; trên test còn 26,3%. Luật này phải tiếp tục tắt.

Ngoài 7 luật đủ bằng chứng, 10 luật còn lại đã bị tắt và không tác động đến kết quả Hybrid.

## Trạng thái áp dụng

Hệ chuyên gia có khả năng giải thích tốt cho một phần dữ liệu nhưng chưa cân bằng giữa 7 ngành. Cấu
hình đã được cập nhật để chỉ bật luật khi đạt đồng thời support 20 trên validation và test, precision
60% trên cả hai tập, validation lift 1,5 và precision gap không quá 15%. Sau hiệu chỉnh, 7/17 luật đang
hoạt động; 10 luật không đạt đã tự động tắt. Luật Game tiếp tục tắt. ID luật không được ghi cố định trong tài liệu vì có thể thay đổi sau seed hoặc migrate; tên luật là định danh nghiệp vụ ổn định hơn.

Kiểm tra lại từng luật bằng `python scripts/calibrate_rules.py`; chỉ dùng `--apply` khi chủ động cập nhật database.
