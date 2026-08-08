# Thống kê bộ dữ liệu

## 1. Nguồn dữ liệu

- Tên trên Kaggle: [Student Academic Performance Dataset with GPA](https://www.kaggle.com/datasets/marryjanety/student-academic-performance-dataset-with-gpa)
- Tác giả đăng tải: Marry Janety.
- Tệp sử dụng trong dự án: `data/raw/data.csv`.
- SHA-256 của tệp hiện tại: `fe6261018e2abbeae52180f21d55166620f4d70fc458f6e116e3b9a9ae7c9056`.

Kaggle là nơi phân phối tệp, không phải bằng chứng độc lập về trường, chương trình đào tạo hoặc quy trình thu thập. Repository không có tài liệu gốc đủ để xác minh các yếu tố này; vì vậy báo cáo chỉ mô tả đây là **bộ dữ liệu công khai trên Kaggle**, không gọi là dữ liệu đại diện cho một trường cụ thể.


## 2. Quy mô và cấu trúc

| Thuộc tính | Giá trị |
|---|---:|
| Số bản ghi | 12.530 |
| Số sinh viên | 895 |
| Số môn học | 14 |
| Số chuyên ngành | 7 |
| Số cột dữ liệu gốc | 5 |
| Bản ghi mỗi sinh viên | 14 |
| Giá trị thiếu | 0 |
| Dòng trùng hoàn toàn | 0 |
| Cặp sinh viên–môn học trùng | 0 |

Dữ liệu gốc ở dạng dài: mỗi dòng là điểm của một sinh viên trong một môn. Khi huấn luyện, dữ liệu được
chuyển thành dạng rộng, mỗi sinh viên là một dòng và 14 cột điểm là đặc trưng đầu vào.

| Cột | Vai trò |
|---|---|
| `student_id` | Mã định danh, không đưa vào mô hình |
| `course_name` | Tên môn học, dùng để tạo 14 cột đặc trưng |
| `score` | Điểm môn học trên thang 100 |
| `major` | Nhãn chuyên ngành cần dự đoán |
| `gpa` | GPA thang 4, dùng cho thống kê, không đưa vào Random Forest |

Frontend và mô hình nhận trực tiếp `score` thang 0–100. Dự án không dùng điểm chữ hoặc GPA thang 4 làm đặc trưng dự đoán.

## 3. Phân bố chuyên ngành

| Chuyên ngành | Sinh viên | Tỷ lệ |
|---|---:|---:|
| Hệ thống Thông minh | 136 | 15,20% |
| Khoa học Dữ liệu | 135 | 15,08% |
| Công nghệ Mạng | 128 | 14,30% |
| Internet vạn vật | 127 | 14,19% |
| Công nghệ Game | 125 | 13,97% |
| Kỹ thuật Phần mềm | 125 | 13,97% |
| Công nghệ Cơ sở dữ liệu | 119 | 13,30% |
| **Tổng** | **895** | **100,00%** |

Lớp lớn nhất có 136 sinh viên và lớp nhỏ nhất có 119 sinh viên, tỷ lệ chênh lệch chỉ 1,14 lần. Bộ dữ
liệu tương đối cân bằng, phù hợp với split phân tầng và đánh giá bằng F1-macro.

## 4. Thống kê điểm

| Chỉ số | Điểm môn học | Điểm trung bình 14 môn | GPA |
|---|---:|---:|---:|
| Số quan sát | 12.530 | 895 | 895 |
| Trung bình | 78,88 | 78,88 | 3,55 |
| Độ lệch chuẩn | 7,09 | 3,04 | 0,14 |
| Nhỏ nhất | 53,32 | 70,93 | 3,19 |
| Q1 | 73,90 | 76,89 | 3,46 |
| Trung vị | 78,75 | 79,17 | 3,56 |
| Q3 | 83,79 | 81,37 | 3,66 |
| Lớn nhất | 100,00 | 84,48 | 3,80 |


## 5. Điểm theo môn học

Mỗi môn có đủ 895 điểm.

| Môn học | Trung bình | Độ lệch chuẩn | Nhỏ nhất | Lớn nhất |
|---|---:|---:|---:|---:|
| Hệ điều hành | 84,13 | 5,84 | 67,93 | 100,00 |
| Thiết kế và phân tích thuật toán | 83,36 | 6,19 | 64,28 | 99,20 |
| Lập trình hướng đối tượng | 81,68 | 5,73 | 64,91 | 100,00 |
| Thống kê cơ bản | 81,47 | 5,28 | 64,48 | 95,09 |
| Công nghệ cơ sở dữ liệu | 81,16 | 6,05 | 62,07 | 97,01 |
| Thuật toán và lập trình | 80,18 | 6,38 | 63,86 | 98,24 |
| Trí tuệ nhân tạo | 79,96 | 7,56 | 61,13 | 100,00 |
| Giải tích | 79,10 | 6,86 | 58,50 | 100,00 |
| Mạng máy tính | 78,67 | 7,55 | 59,17 | 100,00 |
| Đại số tuyến tính | 77,05 | 7,37 | 58,60 | 100,00 |
| Phương pháp thiết kế chương trình | 75,81 | 5,47 | 58,79 | 93,51 |
| Cấu trúc dữ liệu | 75,38 | 5,10 | 61,15 | 90,24 |
| Phát triển Web | 73,17 | 5,78 | 53,32 | 88,82 |
| Toán rời rạc | 73,15 | 5,29 | 58,01 | 90,12 |

## 6. Điểm trung bình theo chuyên ngành

| Chuyên ngành | Điểm trung bình 14 môn | GPA trung bình |
|---|---:|---:|
| Hệ thống Thông minh | 81,89 | 3,69 |
| Kỹ thuật Phần mềm | 81,88 | 3,68 |
| Khoa học Dữ liệu | 81,06 | 3,65 |
| Internet vạn vật | 78,38 | 3,53 |
| Công nghệ Game | 78,36 | 3,53 |
| Công nghệ Cơ sở dữ liệu | 76,64 | 3,45 |
| Công nghệ Mạng | 73,52 | 3,31 |

## 7. Cách sử dụng trong dự án

- Đầu vào mô hình: 14 điểm môn học.
- Nhãn dự đoán: 7 chuyên ngành.
- Split phân tầng cố định: train 537, validation 179, test 179 sinh viên; `random_state = 42`.
- Random Forest tạo xác suất cho cả 7 ngành và trả về Top-3.
- Hệ chuyên gia dùng cùng dữ liệu để kiểm tra support, precision, lift và độ ổn định của luật.
- GPA chỉ dùng để mô tả dữ liệu, không tham gia huấn luyện hoặc suy luận.
- Các kết quả là kiểm chứng nội bộ trên một tệp Kaggle; chưa đại diện cho trường, chương trình đào tạo hoặc khóa sinh viên khác.

Các thống kê có thể tái tạo từ `src/data_loader.py`; kết quả mô hình theo giao thức 60/20/20 nằm trong [OFFLINE_VERIFICATION.md](OFFLINE_VERIFICATION.md).
