# Quy trình xây dựng golden set 0–3

Tài liệu này là biểu mẫu cho kiểm chứng chuyên gia trong tương lai. Dự án hiện **chưa có** golden set và không được ghi kết quả ngoại tuyến là “đã được chuyên gia xác nhận”.

Quy trình này chưa được tích hợp vào dữ liệu vận hành hoặc giao diện; nó chỉ mô tả bước kiểm chứng tiếp theo khi có điều kiện mời chuyên gia.

Không tạo dữ liệu chấm giả để thay thế chuyên gia. Nếu chưa thu thập được golden set, trạng thái học thuật của dự án tiếp tục là `NOT_READY`.

## Mẫu đánh giá

- Chọn tối thiểu 100 hồ sơ, phân tầng theo 7 chuyên ngành và mức điểm.
- Ẩn mã sinh viên, nhãn chuyên ngành thật và kết quả của mô hình.
- Mỗi hồ sơ được ít nhất hai chuyên gia chấm độc lập cả 7 ngành.
- Không dùng hồ sơ golden set để sửa luật, chọn trọng số hoặc huấn luyện mô hình.

| Trường | Ý nghĩa |
|---|---|
| `profile_id` | Mã hồ sơ ẩn danh |
| `evaluator_id` | Mã người đánh giá ẩn danh |
| `major` | Một trong 7 chuyên ngành |
| `relevance` | 0: không phù hợp; 1: hơi phù hợp; 2: phù hợp; 3: rất phù hợp |
| `abstain` | Chuyên gia từ chối chấm khi thiếu bằng chứng |
| `reason_code` | Nhóm lý do chuẩn hóa |
| `notes` | Ghi chú ngắn, không chứa dữ liệu định danh |

Mỗi cặp `profile_id`–`evaluator_id` phải có đúng 7 dòng. Không ép chuyên gia chọn duy nhất một ngành mức 3; một hồ sơ có thể phù hợp với nhiều ngành.

## Kiểm tra chất lượng chấm

1. Tính weighted Cohen's kappa cho từng ngành khi có hai chuyên gia.
2. Dùng Krippendorff's alpha ordinal khi có từ ba chuyên gia hoặc có dữ liệu thiếu.
3. Các hồ sơ bất đồng lớn được thảo luận sau khi hoàn tất vòng chấm độc lập.
4. Lưu cả điểm chấm ban đầu và điểm phân xử; không ghi đè lịch sử.

## Đánh giá mô hình

- Chỉ số chính: NDCG@3 với relevance 0–3.
- Chỉ số phụ: MRR@3, Recall@3 của các ngành relevance >= 2 và tỷ lệ mô hình nên từ chối kết luận.
- Báo cáo theo từng ngành và dùng bootstrap ghép cặp tối thiểu 5.000 lần.
- Chỉ công nhận cải tiến khi khoảng tin cậy 95% của chênh lệch không cho thấy mô hình mới kém baseline quá ngưỡng đã định trước.

Golden set được đóng băng phiên bản trước khi mở kết quả cuối. Nếu dùng nó để điều chỉnh mô hình, phải tạo một tập kiểm tra độc lập mới.

## Đầu ra tối thiểu

- Tệp dữ liệu ẩn danh có version và checksum.
- Biên bản hướng dẫn chấm thống nhất cho tất cả chuyên gia.
- Báo cáo đồng thuận liên chuyên gia.
- Báo cáo NDCG@3, MRR@3 và Recall@3 kèm khoảng tin cậy bootstrap.
- Nhật ký xác nhận golden set chưa từng được dùng để chọn mô hình hoặc sửa luật.
