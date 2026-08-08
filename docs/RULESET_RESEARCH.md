# Khảo sát và nâng cấp tập luật chuyên gia

Tập luật mặc định có phiên bản `2026.08`, gồm 17 luật. Sau hiệu chỉnh, 7 luật đạt toàn bộ cổng chất lượng và được phép hoạt động; 10 luật còn lại tự tắt.

## Phương pháp hiệu chỉnh

Dữ liệu được chia stratified cố định thành 537 mẫu train, 179 validation và
179 test. Trọng số chỉ được tính từ validation:

1. Precision được làm trơn bằng prior hai quan sát theo tỷ lệ nền của ngành.
2. Quality kết hợp khả năng phân biệt với độ tin cậy theo support.
3. Trọng số được ánh xạ vào khoảng 0,05–0,20.
4. Luật chỉ được bật khi validation và test cùng có support từ 20, precision từ
   60%, validation lift từ 1,5 và chênh lệch precision không quá 15 điểm phần trăm.
5. Các luật lồng nhau cùng `rule_family` không cộng dồn; chỉ luật cụ thể nhất
   được dùng.
6. Luật phân biệt cạnh tranh có `priority=10`. Trọng số hiệu lực lấy giá trị lớn
   nhất trong family đã khớp để bằng chứng cụ thể không yếu hơn luật rộng.

Lệnh tái lập:

```bash
python scripts/calibrate_rules.py
python scripts/calibrate_rules.py --apply
```

## Nguồn tri thức

- [ACM/IEEE-CS/AAAI Computer Science Curricula 2023](https://csed.acm.org/)
- [ACM Data Science Curricula 2021](https://www.acm.org/binaries/content/assets/education/curricula-recommendations/dstf_ccdsc2021.pdf)
- [ACM/IEEE Computing Curricula 2020](https://www.acm.org/binaries/content/assets/education/curricula-recommendations/cc2020.pdf)
- [ACM IT competency objectives](https://ccecc.acm.org/guidance/information-technology-transfer/objectives/)
- [ACM Software Engineering knowledge area](https://csed.acm.org/knowledge-areas-software-engineering-se-cs2013-version/)
- [RIT Game Design and Development curriculum](https://www.rit.edu/study/game-design-and-development-bs)

Các nguồn trên định hướng năng lực môn học; ngưỡng điểm và trọng số cụ thể vẫn là giả thuyết của dự án và phải qua kiểm định trên dữ liệu.


## Ánh xạ kiến thức

| Chuyên ngành | Năng lực theo nguồn | Môn hiện có dùng làm tín hiệu |
|---|---|---|
| Data Science | Toán, thống kê, lập trình, dữ liệu | Linear Algebra, Calculus, Basic Statistics |
| Intelligent System | AI, thuật toán, toán–thống kê | Artificial Intelligence, Algorithm Design and Analysis, Basic Statistics |
| Network Technology | Mạng, giao thức, nền tảng hệ thống | Computer Networks |
| Database Technology | Data management, truy vấn, phát triển phần mềm | Database Technology, OOP |
| Internet of Things | Mạng, wireless, embedded, sensor | Computer Networks; Database Technology chỉ là proxy cho luồng dữ liệu |
| Game Technology | Lập trình, OOP, toán, đồ họa tương tác | Programming và OOP; thiếu Graphics/Physics/Game Design |
| Software Engineering | Thiết kế, phát triển, kiểm thử, vòng đời | Programming, OOP, Program Design Methods, Data Structures |

## Chất lượng trên validation

Toàn bộ số liệu trong bảng dưới đây được tính trên cùng validation split 179
mẫu. `Weight` là trọng số sau hiệu chỉnh; luật không đạt quality gate được tắt.
Hiện có 7/17 luật hoạt động.

| Luật | Active | Support | Precision | Lift | Weight |
|---|:---:|---:|---:|---:|---:|
| DS - Nền tảng toán | Có | 24 | 87,5% | 5,43 | 0,1334 |
| DS - Toán và thống kê | Không | 19 | 84,2% | 5,15 | 0,1224 |
| DS - Toán rất cao | Không | 10 | 100% | 5,69 | 0,1125 |
| IS - AI và thuật toán | Có | 29 | 72,4% | 4,56 | 0,1204 |
| IS - AI, thuật toán và thống kê | Có | 25 | 76,0% | 4,74 | 0,1212 |
| NET - Mạng cao | Có | 20 | 85,0% | 5,62 | 0,1251 |
| NET - Mạng rất cao | Không | 12 | 83,3% | 5,26 | 0,1065 |
| NET - Mạng mạnh, CSDL thấp | Không | 15 | 93,3% | 6,01 | 0,1233 |
| DB - CSDL và OOP | Có | 21 | 66,7% | 4,63 | 0,1071 |
| DB - CSDL chuyên sâu | Không | 12 | 83,3% | 5,47 | 0,1066 |
| DB - CSDL mạnh, Mạng thấp | Không | 13 | 92,3% | 6,10 | 0,1170 |
| IoT - Kết nối và dữ liệu | Không | 16 | 75,0% | 4,70 | 0,1081 |
| IoT - Kết nối và dữ liệu mạnh | Không | 4 | 100% | 4,92 | 0,0786 |
| IoT - Lập trình, dữ liệu và kết nối | Có | 27 | 74,1% | 4,82 | 0,1210 |
| GAME - Nền tảng lập trình | Không | 41 | 31,7% | 2,21 | 0,0737 |
| SE - Nền tảng phát triển phần mềm | Có | 22 | 68,2% | 4,56 | 0,1096 |
| SE - Lập trình chuyên sâu | Không | 5 | 100% | 5,40 | 0,0857 |

## Kết quả cơ chế cạnh tranh trên test

- Coverage trên test: 70,39%.
- AI và hệ chuyên gia đồng thuận trên 62,01% mẫu test.
- Trong thử nghiệm tỷ lệ 60/20/20, cấu hình 40% AI / 60% chuyên gia đạt Accuracy
  94,41%, F1-macro 94,49%, log loss 0,3503 và Brier 0,1558 trên test. Vì chỉ trộn khi
  hai tầng đồng thuận, nhãn đứng đầu không đổi so với AI-only trong thử nghiệm này.

Một số luật cạnh tranh trên test đạt precision cao, nhưng các tỷ lệ 100% có support nhỏ không được xem là bằng chứng chắc chắn. Đây vẫn là kiểm chứng nội bộ; cần một khóa sinh viên mới để có
đánh giá ngoài mẫu hoàn toàn độc lập.

## Phân biệt các giao thức đánh giá

- Accuracy `96,65%` và F1-macro `96,68%` trên Dashboard thuộc model artifact được huấn luyện và đánh
  giá theo split phân tầng 80/20 với `random_state=42`.
- Thử nghiệm chọn tỷ lệ hybrid dùng split 60/20/20: train để huấn luyện AI, validation
  để chọn tỷ lệ và test chỉ để báo cáo cuối. Vì giao thức khác nhau, không so sánh trực
  tiếp hai giá trị accuracy.
- Cấu hình triển khai hiện tại là 40% AI / 60% chuyên gia khi hai tầng cùng chọn một
  chuyên ngành đứng đầu. Khi không đồng thuận hoặc hệ chuyên gia không có bằng chứng,
  hệ thống giữ nguyên kết quả AI.
- Dashboard hiện ở chế độ chỉ đọc; việc huấn luyện model chỉ thực hiện bằng
  `python scripts/train.py`.

Tái lập bảng tỷ lệ bằng `python scripts/evaluate_hybrid_weights.py --random-state 42`.
