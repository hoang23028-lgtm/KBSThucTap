# Khảo sát và nâng cấp tập luật chuyên gia

Ngày khảo sát: 2026-07-09
Phiên bản tập luật: `2026.07`

## Phương pháp hiệu chỉnh

Dữ liệu được chia stratified cố định thành 537 mẫu phát triển, 179 validation và
179 test. Trọng số chỉ được tính từ validation:

1. Precision được làm trơn bằng prior hai quan sát theo tỷ lệ nền của ngành.
2. Quality kết hợp khả năng phân biệt với độ tin cậy theo support.
3. Trọng số được ánh xạ vào khoảng 0,05–0,20.
4. Luật bị tắt nếu validation support dưới 5 hoặc precision dưới 60%.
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

- ACM/IEEE-CS/AAAI CS2023:
  https://csed.acm.org/wp-content/uploads/2025/11/CS2023-Report.htm
- ACM Data Science Curricula 2021:
  https://www.acm.org/binaries/content/assets/education/curricula-recommendations/dstf_ccdsc2021.pdf
- ACM/IEEE Computing Curricula 2020:
  https://www.acm.org/binaries/content/assets/education/curricula-recommendations/cc2020.pdf
- ACM IT competency objectives:
  https://ccecc.acm.org/guidance/information-technology-transfer/objectives/
- ACM Software Engineering knowledge area:
  https://csed.acm.org/knowledge-areas-software-engineering-se-cs2013-version/
- RIT Game Design and Development curriculum:
  https://www.rit.edu/study/game-design-and-development-bs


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

## Chất lượng bộ luật mới

| Luật | Số mẫu khớp | Precision | Recall |
|---|---:|---:|---:|
| DS - Nền tảng toán | 130 | 92,3% | 88,9% |
| DS - Toán và thống kê | 91 | 90,1% | 60,7% |
| DS - Toán rất cao | 62 | 100% | 45,9% |
| IS - AI và thuật toán | 120 | 73,3% | 64,7% |
| IS - AI, thuật toán và thống kê | 104 | 79,8% | 61,0% |
| NET - Mạng cao | 119 | 78,2% | 72,7% |
| NET - Mạng rất cao | 73 | 87,7% | 50,0% |
| NET - Mạng mạnh, CSDL thấp | 15 validation | 93,3% | — |
| DB - CSDL và OOP | 115 | 67,8% | 65,5% |
| DB - CSDL chuyên sâu | 53 | 84,9% | 37,8% |
| DB - CSDL mạnh, Mạng thấp | 13 validation | 92,3% | — |
| IoT - Kết nối và dữ liệu | 104 | 66,3% | 54,3% |
| IoT - Kết nối và dữ liệu mạnh | 39 | 89,7% | 27,6% |
| IoT - Kết nối và CSDL nổi trội | 9 validation | 88,9% | — |
| GAME - Nền tảng lập trình | 205 | 29,3% | 48,0% |
| SE - Nền tảng phát triển phần mềm | 106 | 76,4% | 64,8% |
| SE - Lập trình chuyên sâu | 28 | 100% | 22,4% |

## Kết quả cơ chế cạnh tranh trên test

- Coverage toàn bộ: 67,04%.
- Expert accuracy khi có bằng chứng: 88,33% (trước cơ chế: 85,83%).
- Riêng Network–IoT–Database: coverage 72,0%, accuracy khi có bằng chứng 87,04%.
- AI và Hybrid cùng đạt 96,65%; luật không làm giảm accuracy của AI.

Các luật cạnh tranh trên test đạt precision 86,7% cho Network, 100% cho Database
và 100% cho IoT. Đây vẫn là kiểm chứng nội bộ; cần một khóa sinh viên mới để có
đánh giá ngoài mẫu hoàn toàn độc lập.
