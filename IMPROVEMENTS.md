# Các cải tiến đã triển khai

Tài liệu này tóm tắt các thay đổi đang tồn tại trong phiên bản hiện tại.

## Dữ liệu và lưu trữ

- Chuyển tập luật và lịch sử gợi ý sang SQLite.
- Bổ sung transaction nguyên tử khi thay toàn bộ tập luật.
- Tự động nâng cấp schema cho database cũ.
- Đóng kết nối SQLite sau mỗi thao tác.
- Lưu dữ liệu lịch sử dưới dạng JSON hợp lệ.

## Hệ chuyên gia

- Chuẩn hóa và kiểm tra cấu trúc luật trước khi lưu.
- Hỗ trợ đọc dữ liệu `conditions` từng bị JSON hóa hai lần.
- Nhóm luật bằng `rule_family` để tránh cộng dồn bằng chứng lồng nhau.
- Hỗ trợ `priority` cho các luật phân biệt cạnh tranh.
- Lưu support, precision, lift và quality score của từng luật.
- Hiệu chỉnh trọng số trên validation split bằng `scripts/calibrate_rules.py`.
- Chỉ kết hợp luật với mô hình khi hai tầng đồng thuận.

## Mô hình và đánh giá

- Huấn luyện Random Forest với stratified split và cross-validation.
- Lưu F1-macro, accuracy, log loss và độ lệch cross-validation.
- Lưu phiên bản thư viện, hash dữ liệu, miền điểm và danh sách đặc trưng.
- Kiểm tra tính tương thích khi tải model.
- Cảnh báo khi điểm đầu vào nằm ngoài miền dữ liệu huấn luyện.

## Ứng dụng

- Quản trị luật bằng Streamlit và xác thực qua `ADMIN_PASSWORD`.
- Chỉ cho phép huấn luyện lại model sau khi đăng nhập quản trị.
- Xóa prediction cache khi model hoặc tập luật thay đổi.
- Chỉ lưu lịch sử khi người dùng chủ động bật tùy chọn.
- Hiển thị quality metrics và priority của luật trên trang quản trị.

## Kiểm tra

```bash
python -m unittest discover -s tests -v
python scripts/analyze_rules_quality.py
python scripts/calibrate_rules.py
```

Last updated: 2026-07-09
